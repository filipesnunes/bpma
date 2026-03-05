from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.api.deps import get_current_user, require_roles
from app.db.session import get_db
from app.models import RoleName, Template, TemplateField, User
from app.schemas.templates import (
    TemplateCreate,
    TemplateRead,
    TemplateSeedResult,
    TemplateSummary,
    TemplateUpdate,
)
from app.services.template_seed import seed_default_templates

router = APIRouter()


@router.get("", response_model=list[TemplateSummary])
def list_templates(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> list[TemplateSummary]:
    templates = db.scalars(select(Template).order_by(Template.name)).all()
    return [
        TemplateSummary(
            id=template.id,
            key=template.key,
            name=template.name,
            frequency=template.frequency,
            is_active=template.is_active,
        )
        for template in templates
    ]


@router.get("/{template_id}", response_model=TemplateRead)
def get_template(
    template_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> TemplateRead:
    template = db.scalar(select(Template).where(Template.id == template_id).options(joinedload(Template.fields)))
    if template is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Template não encontrado")
    return template


@router.post("", response_model=TemplateRead, status_code=status.HTTP_201_CREATED)
def create_template(
    payload: TemplateCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(RoleName.admin, RoleName.quality)),
) -> TemplateRead:
    exists = db.scalar(select(Template).where(Template.key == payload.key))
    if exists:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Template já existe")

    template = Template(
        key=payload.key,
        name=payload.name,
        description=payload.description,
        frequency=payload.frequency,
        is_active=payload.is_active,
        sector_id=payload.sector_id,
    )
    db.add(template)
    db.flush()

    for field in payload.fields:
        db.add(TemplateField(template_id=template.id, **field.model_dump()))

    db.commit()
    db.refresh(template)
    db.refresh(template, attribute_names=["fields"])
    return template


@router.put("/{template_id}", response_model=TemplateRead)
def update_template(
    template_id: int,
    payload: TemplateUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(RoleName.admin, RoleName.quality)),
) -> TemplateRead:
    template = db.get(Template, template_id)
    if template is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Template não encontrado")

    for key, value in payload.model_dump(exclude_none=True).items():
        setattr(template, key, value)

    db.commit()
    db.refresh(template)
    db.refresh(template, attribute_names=["fields"])
    return template


@router.delete("/{template_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_template(
    template_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(RoleName.admin)),
) -> None:
    template = db.get(Template, template_id)
    if template is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Template não encontrado")
    db.delete(template)
    db.commit()


@router.post("/seed/defaults", response_model=TemplateSeedResult)
def seed_templates_endpoint(
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(RoleName.admin, RoleName.quality)),
) -> TemplateSeedResult:
    created, updated = seed_default_templates(db)
    db.commit()
    return TemplateSeedResult(created=created, updated=updated)
