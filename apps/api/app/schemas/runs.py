from datetime import date, datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from app.models import RunStatus, ShiftType


class RunItemInput(BaseModel):
    field_id: int | None = None
    field_key: str
    value_json: Any = None
    is_nonconformity: bool = False
    note: str | None = None


class RunCreate(BaseModel):
    template_id: int
    sector_id: int | None = None
    shift: ShiftType | None = None
    run_date: date
    corrective_action_summary: str | None = None
    items: list[RunItemInput] = Field(default_factory=list)


class RunItemRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    field_id: int | None = None
    field_key: str
    value_json: Any = None
    is_nonconformity: bool
    note: str | None = None


class RunRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    template_id: int
    sector_id: int | None = None
    executed_by_id: int
    shift: ShiftType | None = None
    run_date: date
    status: RunStatus
    corrective_action_summary: str | None = None
    has_nonconformity: bool
    submitted_at: datetime
    items: list[RunItemRead] = Field(default_factory=list)


class RunValidationIssue(BaseModel):
    field_key: str
    message: str
    critical: bool = False


class RunCreateResponse(BaseModel):
    run: RunRead
    opened_nonconformity_id: int | None = None
    issues: list[RunValidationIssue] = Field(default_factory=list)
