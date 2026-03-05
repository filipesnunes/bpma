from datetime import date

from pydantic import BaseModel, Field


class PendingItem(BaseModel):
    template_id: int
    template_name: str
    missing_runs: int


class AlertItem(BaseModel):
    type: str
    message: str
    reference_id: int | None = None


class OverdueItem(BaseModel):
    type: str
    message: str
    days_overdue: int


class DashboardHomeResponse(BaseModel):
    date: date
    pending_by_template: list[PendingItem] = Field(default_factory=list)
    nonconformity_alerts: list[AlertItem] = Field(default_factory=list)
    overdue_items: list[OverdueItem] = Field(default_factory=list)
