from datetime import date
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from app.models import FieldType, TemplateFrequency


class TemplateFieldBase(BaseModel):
    key: str
    label: str
    field_type: FieldType
    required: bool = False
    is_critical: bool = False
    options_json: dict | list | None = None
    validation_json: dict | None = None
    order_index: int = 0


class TemplateFieldCreate(TemplateFieldBase):
    pass


class TemplateFieldRead(TemplateFieldBase):
    model_config = ConfigDict(from_attributes=True)

    id: int


class TemplateBase(BaseModel):
    key: str
    name: str
    description: str | None = None
    frequency: TemplateFrequency
    is_active: bool = True
    sector_id: int | None = None


class TemplateCreate(TemplateBase):
    fields: list[TemplateFieldCreate] = Field(default_factory=list)


class TemplateUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    frequency: TemplateFrequency | None = None
    is_active: bool | None = None
    sector_id: int | None = None


class TemplateRead(TemplateBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    fields: list[TemplateFieldRead] = Field(default_factory=list)


class TemplateSeedResult(BaseModel):
    created: int
    updated: int


class DailyTemplateStatus(BaseModel):
    template_id: int
    template_name: str
    date: date
    is_pending: bool
    expected_frequency: TemplateFrequency


class TemplateSummary(BaseModel):
    id: int
    key: str
    name: str
    frequency: TemplateFrequency
    is_active: bool
