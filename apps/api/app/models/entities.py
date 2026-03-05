from __future__ import annotations

import enum
from datetime import date, datetime

from sqlalchemy import (
    JSON,
    Boolean,
    Date,
    DateTime,
    Enum,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class RoleName(str, enum.Enum):
    operator = "operator"
    supervisor = "supervisor"
    quality = "quality"
    admin = "admin"


class TemplateFrequency(str, enum.Enum):
    daily = "daily"
    weekly = "weekly"
    on_receiving = "on_receiving"
    per_operation = "per_operation"


class FieldType(str, enum.Enum):
    text = "text"
    textarea = "textarea"
    number = "number"
    date = "date"
    time = "time"
    datetime = "datetime"
    boolean = "boolean"
    select = "select"
    checklist = "checklist"


class ShiftType(str, enum.Enum):
    manha = "manha"
    tarde = "tarde"
    madrugada = "madrugada"


class RunStatus(str, enum.Enum):
    completed = "completed"
    pending = "pending"


class NonConformityStatus(str, enum.Enum):
    open = "open"
    in_progress = "in_progress"
    closed = "closed"


class NonConformitySeverity(str, enum.Enum):
    low = "low"
    medium = "medium"
    high = "high"
    critical = "critical"


class EquipmentCategory(str, enum.Enum):
    refrigerated = "refrigerated"
    freezer = "freezer"
    hot = "hot"


class CleaningType(str, enum.Enum):
    daily = "daily"
    weekly = "weekly"


class ConformityStatus(str, enum.Enum):
    C = "C"
    NC = "NC"


class Role(Base):
    __tablename__ = "roles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[RoleName] = mapped_column(Enum(RoleName), unique=True, nullable=False)
    description: Mapped[str | None] = mapped_column(String(255), nullable=True)

    users: Mapped[list[User]] = relationship("User", back_populates="role")


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    role_id: Mapped[int] = mapped_column(ForeignKey("roles.id"), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    role: Mapped[Role] = relationship("Role", back_populates="users")


class Sector(Base):
    __tablename__ = "sectors"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    templates: Mapped[list[Template]] = relationship("Template", back_populates="sector")


class Template(Base):
    __tablename__ = "templates"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    key: Mapped[str] = mapped_column(String(80), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(180), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    frequency: Mapped[TemplateFrequency] = mapped_column(Enum(TemplateFrequency), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    sector_id: Mapped[int | None] = mapped_column(ForeignKey("sectors.id"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    sector: Mapped[Sector | None] = relationship("Sector", back_populates="templates")
    fields: Mapped[list[TemplateField]] = relationship(
        "TemplateField", back_populates="template", cascade="all, delete-orphan", order_by="TemplateField.order_index"
    )
    runs: Mapped[list[Run]] = relationship("Run", back_populates="template")


class TemplateField(Base):
    __tablename__ = "template_fields"
    __table_args__ = (UniqueConstraint("template_id", "key", name="uq_template_field_key"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    template_id: Mapped[int] = mapped_column(ForeignKey("templates.id", ondelete="CASCADE"), nullable=False)
    key: Mapped[str] = mapped_column(String(80), nullable=False)
    label: Mapped[str] = mapped_column(String(180), nullable=False)
    field_type: Mapped[FieldType] = mapped_column(Enum(FieldType), nullable=False)
    required: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_critical: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    options_json: Mapped[dict | list | None] = mapped_column(JSON, nullable=True)
    validation_json: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    order_index: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    template: Mapped[Template] = relationship("Template", back_populates="fields")


class Run(Base):
    __tablename__ = "runs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    template_id: Mapped[int] = mapped_column(ForeignKey("templates.id"), nullable=False)
    sector_id: Mapped[int | None] = mapped_column(ForeignKey("sectors.id"), nullable=True)
    executed_by_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    shift: Mapped[ShiftType | None] = mapped_column(Enum(ShiftType), nullable=True)
    run_date: Mapped[date] = mapped_column(Date, nullable=False)
    status: Mapped[RunStatus] = mapped_column(Enum(RunStatus), default=RunStatus.completed, nullable=False)
    corrective_action_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    has_nonconformity: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    submitted_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    template: Mapped[Template] = relationship("Template", back_populates="runs")
    executed_by: Mapped[User] = relationship("User")
    items: Mapped[list[RunItem]] = relationship("RunItem", back_populates="run", cascade="all, delete-orphan")


class RunItem(Base):
    __tablename__ = "run_items"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    run_id: Mapped[int] = mapped_column(ForeignKey("runs.id", ondelete="CASCADE"), nullable=False)
    field_id: Mapped[int | None] = mapped_column(ForeignKey("template_fields.id"), nullable=True)
    field_key: Mapped[str] = mapped_column(String(80), nullable=False)
    value_json: Mapped[dict | list | str | int | float | bool | None] = mapped_column(JSON, nullable=True)
    is_nonconformity: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    note: Mapped[str | None] = mapped_column(Text, nullable=True)

    run: Mapped[Run] = relationship("Run", back_populates="items")


class NonConformity(Base):
    __tablename__ = "nonconformities"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    template_id: Mapped[int | None] = mapped_column(ForeignKey("templates.id"), nullable=True)
    run_id: Mapped[int | None] = mapped_column(ForeignKey("runs.id"), nullable=True)
    sector_id: Mapped[int | None] = mapped_column(ForeignKey("sectors.id"), nullable=True)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    corrective_action: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[NonConformityStatus] = mapped_column(
        Enum(NonConformityStatus), default=NonConformityStatus.open, nullable=False
    )
    severity: Mapped[NonConformitySeverity] = mapped_column(
        Enum(NonConformitySeverity), default=NonConformitySeverity.medium, nullable=False
    )
    responsible_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    due_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    opened_by_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    closed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)


class Attachment(Base):
    __tablename__ = "attachments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    run_id: Mapped[int | None] = mapped_column(ForeignKey("runs.id", ondelete="CASCADE"), nullable=True)
    nonconformity_id: Mapped[int | None] = mapped_column(
        ForeignKey("nonconformities.id", ondelete="CASCADE"), nullable=True
    )
    original_filename: Mapped[str] = mapped_column(String(255), nullable=False)
    stored_path: Mapped[str] = mapped_column(String(255), nullable=False)
    mime_type: Mapped[str | None] = mapped_column(String(120), nullable=True)
    uploaded_by_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)


class Equipment(Base):
    __tablename__ = "equipments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(180), nullable=False)
    category: Mapped[EquipmentCategory] = mapped_column(Enum(EquipmentCategory), nullable=False)
    sector_id: Mapped[int | None] = mapped_column(ForeignKey("sectors.id"), nullable=True)
    ideal_min_c: Mapped[float | None] = mapped_column(Float, nullable=True)
    ideal_max_c: Mapped[float | None] = mapped_column(Float, nullable=True)


class EquipmentTemperatureLog(Base):
    __tablename__ = "equipment_temperature_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    equipment_id: Mapped[int] = mapped_column(ForeignKey("equipments.id"), nullable=False)
    run_id: Mapped[int | None] = mapped_column(ForeignKey("runs.id"), nullable=True)
    shift: Mapped[ShiftType | None] = mapped_column(Enum(ShiftType), nullable=True)
    logged_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    temperature_c: Mapped[float] = mapped_column(Float, nullable=False)
    corrective_action: Mapped[str | None] = mapped_column(Text, nullable=True)
    responsible_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    nonconformity_id: Mapped[int | None] = mapped_column(ForeignKey("nonconformities.id"), nullable=True)


class BuffetTemperatureLog(Base):
    __tablename__ = "buffet_temperature_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    run_id: Mapped[int | None] = mapped_column(ForeignKey("runs.id"), nullable=True)
    product: Mapped[str] = mapped_column(String(180), nullable=False)
    equipment_name: Mapped[str | None] = mapped_column(String(180), nullable=True)
    product_temp_c: Mapped[float] = mapped_column(Float, nullable=False)
    equipment_temp_c: Mapped[float | None] = mapped_column(Float, nullable=True)
    reference_temp_c: Mapped[float | None] = mapped_column(Float, nullable=True)
    corrective_action_code: Mapped[str | None] = mapped_column(String(20), nullable=True)
    responsible_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    logged_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    nonconformity_id: Mapped[int | None] = mapped_column(ForeignKey("nonconformities.id"), nullable=True)


class ReceivingLog(Base):
    __tablename__ = "receiving_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    run_id: Mapped[int | None] = mapped_column(ForeignKey("runs.id"), nullable=True)
    log_date: Mapped[date] = mapped_column(Date, nullable=False)
    product_type: Mapped[str | None] = mapped_column(String(120), nullable=True)
    product: Mapped[str] = mapped_column(String(180), nullable=False)
    supplier: Mapped[str] = mapped_column(String(180), nullable=False)
    invoice_number: Mapped[str | None] = mapped_column(String(120), nullable=True)
    batch_or_manufacture: Mapped[str | None] = mapped_column(String(120), nullable=True)
    expiration_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    sif: Mapped[str | None] = mapped_column(String(120), nullable=True)
    temperature_c: Mapped[float | None] = mapped_column(Float, nullable=True)
    transport_status: Mapped[ConformityStatus] = mapped_column(Enum(ConformityStatus), nullable=False)
    sensory_status: Mapped[ConformityStatus] = mapped_column(Enum(ConformityStatus), nullable=False)
    packaging_status: Mapped[ConformityStatus] = mapped_column(Enum(ConformityStatus), nullable=False)
    corrective_action: Mapped[str | None] = mapped_column(Text, nullable=True)
    receiver_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    nonconformity_id: Mapped[int | None] = mapped_column(ForeignKey("nonconformities.id"), nullable=True)


class CleaningLog(Base):
    __tablename__ = "cleaning_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    run_id: Mapped[int | None] = mapped_column(ForeignKey("runs.id"), nullable=True)
    cleaning_type: Mapped[CleaningType] = mapped_column(Enum(CleaningType), nullable=False)
    area: Mapped[str] = mapped_column(String(180), nullable=False)
    item_name: Mapped[str] = mapped_column(String(180), nullable=False)
    status: Mapped[ConformityStatus] = mapped_column(Enum(ConformityStatus), nullable=False)
    product_used: Mapped[str | None] = mapped_column(String(180), nullable=True)
    responsible_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    supervisor_name: Mapped[str | None] = mapped_column(String(180), nullable=True)
    logged_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    nonconformity_id: Mapped[int | None] = mapped_column(ForeignKey("nonconformities.id"), nullable=True)
