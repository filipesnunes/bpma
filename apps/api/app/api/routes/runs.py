from datetime import timedelta

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import and_, select
from sqlalchemy.orm import Session, joinedload

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models import NonConformity, NonConformitySeverity, Run, RunItem, RunStatus, Template, User
from app.schemas.runs import RunCreate, RunCreateResponse, RunRead, RunValidationIssue
from app.services.rules import RuleIssue, build_nonconformity_description, evaluate_run_payload

router = APIRouter()


@router.post("", response_model=RunCreateResponse, status_code=status.HTTP_201_CREATED)
def create_run(
    payload: RunCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> RunCreateResponse:
    template = db.scalar(select(Template).where(Template.id == payload.template_id).options(joinedload(Template.fields)))
    if template is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Template não encontrado")

    fields_by_key = {field.key: field for field in template.fields}
    items_by_key = {item.field_key: item.value_json for item in payload.items}
    explicit_nonconformity_keys = {item.field_key for item in payload.items if item.is_nonconformity}

    issues, open_nc, requires_corrective_action = evaluate_run_payload(
        template=template,
        fields_by_key=fields_by_key,
        items_by_key=items_by_key,
        explicit_nonconformity_keys=explicit_nonconformity_keys,
    )

    corrective_action_payload = payload.corrective_action_summary or str(items_by_key.get("corrective_action", "")).strip()
    if requires_corrective_action and not corrective_action_payload:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Ação corretiva obrigatória para item crítico não conforme",
        )

    run = Run(
        template_id=payload.template_id,
        sector_id=payload.sector_id,
        executed_by_id=current_user.id,
        shift=payload.shift,
        run_date=payload.run_date,
        status=RunStatus.completed,
        corrective_action_summary=payload.corrective_action_summary,
        has_nonconformity=open_nc,
    )
    db.add(run)
    db.flush()

    for item in payload.items:
        db.add(
            RunItem(
                run_id=run.id,
                field_id=item.field_id or (fields_by_key[item.field_key].id if item.field_key in fields_by_key else None),
                field_key=item.field_key,
                value_json=item.value_json,
                is_nonconformity=item.is_nonconformity,
                note=item.note,
            )
        )

    opened_nonconformity_id: int | None = None
    if open_nc:
        nc = NonConformity(
            template_id=template.id,
            run_id=run.id,
            sector_id=payload.sector_id,
            description=build_nonconformity_description(template.name, issues),
            corrective_action=corrective_action_payload or payload.corrective_action_summary,
            severity=NonConformitySeverity.high,
            responsible_user_id=current_user.id,
            due_date=payload.run_date + timedelta(days=1),
            opened_by_id=current_user.id,
        )
        db.add(nc)
        db.flush()
        opened_nonconformity_id = nc.id

    db.commit()

    run = db.scalar(select(Run).where(Run.id == run.id).options(joinedload(Run.items)))
    if run is None:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Falha ao persistir execução")

    return RunCreateResponse(
        run=RunRead.model_validate(run),
        opened_nonconformity_id=opened_nonconformity_id,
        issues=[RunValidationIssue(field_key=i.field_key, message=i.message, critical=i.critical) for i in issues],
    )


@router.get("", response_model=list[RunRead])
def list_runs(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
    template_id: int | None = Query(default=None),
) -> list[RunRead]:
    filters = []
    if template_id is not None:
        filters.append(Run.template_id == template_id)

    stmt = select(Run).options(joinedload(Run.items)).order_by(Run.submitted_at.desc())
    if filters:
        stmt = stmt.where(and_(*filters))

    runs = db.scalars(stmt).all()
    return [RunRead.model_validate(run) for run in runs]


@router.get("/{run_id}", response_model=RunRead)
def get_run(
    run_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> RunRead:
    run = db.scalar(select(Run).where(Run.id == run_id).options(joinedload(Run.items)))
    if run is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Execução não encontrada")
    return RunRead.model_validate(run)
