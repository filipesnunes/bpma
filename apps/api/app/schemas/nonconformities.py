from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models import NonConformitySeverity, NonConformityStatus


class NonConformityBase(BaseModel):
    description: str
    corrective_action: str | None = None
    responsible_user_id: int | None = None
    due_date: date | None = None
    severity: NonConformitySeverity = NonConformitySeverity.medium


class NonConformityCreate(NonConformityBase):
    template_id: int | None = None
    run_id: int | None = None
    sector_id: int | None = None


class NonConformityUpdate(BaseModel):
    corrective_action: str | None = None
    responsible_user_id: int | None = None
    due_date: date | None = None
    status: NonConformityStatus | None = None


class NonConformityRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    template_id: int | None = None
    run_id: int | None = None
    sector_id: int | None = None
    description: str
    corrective_action: str | None = None
    status: NonConformityStatus
    severity: NonConformitySeverity
    responsible_user_id: int | None = None
    due_date: date | None = None
    opened_by_id: int | None = None
    closed_at: datetime | None = None
    created_at: datetime


class CloseNonConformityRequest(BaseModel):
    evidence_attachment_id: int | None = None
    closure_note: str | None = None


class NonConformityListResponse(BaseModel):
    items: list[NonConformityRead] = Field(default_factory=list)
