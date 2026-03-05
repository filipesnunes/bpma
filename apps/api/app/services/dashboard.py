from __future__ import annotations

from datetime import date

from sqlalchemy import and_, func, select
from sqlalchemy.orm import Session

from app.models import NonConformity, NonConformityStatus, Run, Template, TemplateFrequency
from app.schemas.dashboard import AlertItem, OverdueItem, PendingItem


def get_pending_templates(db: Session, target_date: date) -> list[PendingItem]:
    templates = db.scalars(select(Template).where(Template.is_active.is_(True))).all()
    pending_items: list[PendingItem] = []

    for template in templates:
        if template.frequency not in {TemplateFrequency.daily, TemplateFrequency.weekly}:
            continue

        run_count = db.scalar(
            select(func.count(Run.id)).where(and_(Run.template_id == template.id, Run.run_date == target_date))
        )
        expected = 1
        missing = max(0, expected - int(run_count or 0))
        if missing > 0:
            pending_items.append(
                PendingItem(template_id=template.id, template_name=template.name, missing_runs=missing)
            )

    return pending_items


def get_nc_alerts(db: Session) -> list[AlertItem]:
    ncs = db.scalars(
        select(NonConformity).where(NonConformity.status != NonConformityStatus.closed).order_by(NonConformity.created_at.desc())
    ).all()
    return [
        AlertItem(
            type="nonconformity",
            message=f"NC #{nc.id} aberta ({nc.status.value}) - {nc.description[:120]}",
            reference_id=nc.id,
        )
        for nc in ncs
    ]


def get_oil_strip_overdue(db: Session, target_date: date) -> list[OverdueItem]:
    oil_template = db.scalar(select(Template).where(Template.key == "oil_quality"))
    if oil_template is None:
        return []

    latest_run_date = db.scalar(
        select(func.max(Run.run_date)).where(Run.template_id == oil_template.id)
    )

    if latest_run_date is None:
        return [
            OverdueItem(
                type="oil_strip",
                message="Sem registro de qualidade do óleo",
                days_overdue=999,
            )
        ]

    days = (target_date - latest_run_date).days
    if days > 3:
        return [
            OverdueItem(
                type="oil_strip",
                message="Fita do óleo sem registro há mais de 3 dias",
                days_overdue=days,
            )
        ]

    return []
