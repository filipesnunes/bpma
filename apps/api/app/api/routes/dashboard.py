from datetime import date

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models import User
from app.schemas.dashboard import DashboardHomeResponse
from app.services.dashboard import get_nc_alerts, get_oil_strip_overdue, get_pending_templates

router = APIRouter()


@router.get("/home", response_model=DashboardHomeResponse)
def home_dashboard(
    target_date: date | None = None,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> DashboardHomeResponse:
    target_date = target_date or date.today()
    return DashboardHomeResponse(
        date=target_date,
        pending_by_template=get_pending_templates(db, target_date),
        nonconformity_alerts=get_nc_alerts(db),
        overdue_items=get_oil_strip_overdue(db, target_date),
    )
