from datetime import date, datetime

from pydantic import BaseModel, ConfigDict

from app.models import CleaningType, ConformityStatus, ShiftType


class EquipmentTemperatureLogCreate(BaseModel):
    equipment_id: int
    run_id: int | None = None
    shift: ShiftType | None = None
    temperature_c: float
    corrective_action: str | None = None


class EquipmentTemperatureLogRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    equipment_id: int
    run_id: int | None = None
    shift: ShiftType | None = None
    temperature_c: float
    corrective_action: str | None = None
    responsible_user_id: int
    nonconformity_id: int | None = None
    logged_at: datetime


class BuffetTemperatureLogCreate(BaseModel):
    run_id: int | None = None
    product: str
    equipment_name: str | None = None
    product_temp_c: float
    equipment_temp_c: float | None = None
    reference_temp_c: float | None = None
    corrective_action_code: str | None = None


class BuffetTemperatureLogRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    run_id: int | None = None
    product: str
    equipment_name: str | None = None
    product_temp_c: float
    equipment_temp_c: float | None = None
    reference_temp_c: float | None = None
    corrective_action_code: str | None = None
    responsible_user_id: int
    nonconformity_id: int | None = None
    logged_at: datetime


class ReceivingLogCreate(BaseModel):
    run_id: int | None = None
    log_date: date
    product_type: str | None = None
    product: str
    supplier: str
    invoice_number: str | None = None
    batch_or_manufacture: str | None = None
    expiration_date: date | None = None
    sif: str | None = None
    temperature_c: float | None = None
    transport_status: ConformityStatus
    sensory_status: ConformityStatus
    packaging_status: ConformityStatus
    corrective_action: str | None = None


class ReceivingLogRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    run_id: int | None = None
    log_date: date
    product_type: str | None = None
    product: str
    supplier: str
    invoice_number: str | None = None
    temperature_c: float | None = None
    transport_status: ConformityStatus
    sensory_status: ConformityStatus
    packaging_status: ConformityStatus
    corrective_action: str | None = None
    receiver_user_id: int
    nonconformity_id: int | None = None


class CleaningLogCreate(BaseModel):
    run_id: int | None = None
    cleaning_type: CleaningType
    area: str
    item_name: str
    status: ConformityStatus
    product_used: str | None = None
    supervisor_name: str | None = None


class CleaningLogRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    run_id: int | None = None
    cleaning_type: CleaningType
    area: str
    item_name: str
    status: ConformityStatus
    product_used: str | None = None
    supervisor_name: str | None = None
    responsible_user_id: int
    nonconformity_id: int | None = None
    logged_at: datetime
