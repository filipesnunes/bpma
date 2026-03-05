from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, require_roles
from app.db.session import get_db
from app.models import NonConformity, NonConformityStatus, RoleName, User
from app.schemas.nonconformities import (
    CloseNonConformityRequest,
    NonConformityCreate,
    NonConformityListResponse,
    NonConformityRead,
    NonConformityUpdate,
)

router = APIRouter()


@router.get("", response_model=NonConformityListResponse)
def list_nonconformities(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
    status_filter: NonConformityStatus | None = Query(default=None, alias="status"),
) -> NonConformityListResponse:
    stmt = select(NonConformity).order_by(NonConformity.created_at.desc())
    if status_filter is not None:
        stmt = stmt.where(NonConformity.status == status_filter)
    items = db.scalars(stmt).all()
    return NonConformityListResponse(items=[NonConformityRead.model_validate(item) for item in items])


@router.get("/{nc_id}", response_model=NonConformityRead)
def get_nonconformity(
    nc_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> NonConformityRead:
    nc = db.get(NonConformity, nc_id)
    if nc is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="NC não encontrada")
    return NonConformityRead.model_validate(nc)


@router.post("", response_model=NonConformityRead, status_code=status.HTTP_201_CREATED)
def create_nonconformity(
    payload: NonConformityCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(RoleName.supervisor, RoleName.quality, RoleName.admin)),
) -> NonConformityRead:
    nc = NonConformity(**payload.model_dump(), opened_by_id=current_user.id)
    db.add(nc)
    db.commit()
    db.refresh(nc)
    return NonConformityRead.model_validate(nc)


@router.patch("/{nc_id}", response_model=NonConformityRead)
def update_nonconformity(
    nc_id: int,
    payload: NonConformityUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(RoleName.supervisor, RoleName.quality, RoleName.admin)),
) -> NonConformityRead:
    nc = db.get(NonConformity, nc_id)
    if nc is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="NC não encontrada")

    for key, value in payload.model_dump(exclude_none=True).items():
        setattr(nc, key, value)

    if nc.status == NonConformityStatus.closed and nc.closed_at is None:
        nc.closed_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(nc)
    return NonConformityRead.model_validate(nc)


@router.post("/{nc_id}/close", response_model=NonConformityRead)
def close_nonconformity(
    nc_id: int,
    payload: CloseNonConformityRequest,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(RoleName.supervisor, RoleName.quality, RoleName.admin)),
) -> NonConformityRead:
    nc = db.get(NonConformity, nc_id)
    if nc is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="NC não encontrada")

    nc.status = NonConformityStatus.closed
    nc.closed_at = datetime.now(timezone.utc)
    if payload.closure_note:
        closure_note = f"\n[ENCERRAMENTO] {payload.closure_note}"
        nc.corrective_action = (nc.corrective_action or "") + closure_note

    db.commit()
    db.refresh(nc)
    return NonConformityRead.model_validate(nc)
