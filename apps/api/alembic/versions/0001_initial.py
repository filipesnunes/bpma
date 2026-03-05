"""initial schema

Revision ID: 0001_initial
Revises:
Create Date: 2026-03-05 00:00:00.000000
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "0001_initial"
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


role_enum = sa.Enum("operator", "supervisor", "quality", "admin", name="rolename")
template_frequency_enum = sa.Enum("daily", "weekly", "on_receiving", "per_operation", name="templatefrequency")
field_type_enum = sa.Enum(
    "text",
    "textarea",
    "number",
    "date",
    "time",
    "datetime",
    "boolean",
    "select",
    "checklist",
    name="fieldtype",
)
shift_enum = sa.Enum("manha", "tarde", "madrugada", name="shifttype")
run_status_enum = sa.Enum("completed", "pending", name="runstatus")
nc_status_enum = sa.Enum("open", "in_progress", "closed", name="nonconformitystatus")
nc_severity_enum = sa.Enum("low", "medium", "high", "critical", name="nonconformityseverity")
equipment_category_enum = sa.Enum("refrigerated", "freezer", "hot", name="equipmentcategory")
cleaning_type_enum = sa.Enum("daily", "weekly", name="cleaningtype")
conformity_status_enum = sa.Enum("C", "NC", name="conformitystatus")


def upgrade() -> None:
    op.create_table(
        "roles",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", role_enum, nullable=False, unique=True),
        sa.Column("description", sa.String(length=255), nullable=True),
    )

    op.create_table(
        "sectors",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(length=120), nullable=False, unique=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )

    op.create_table(
        "templates",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("key", sa.String(length=80), nullable=False, unique=True),
        sa.Column("name", sa.String(length=180), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("frequency", template_frequency_enum, nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("sector_id", sa.Integer(), sa.ForeignKey("sectors.id"), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )

    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=False, unique=True),
        sa.Column("password_hash", sa.String(length=255), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("role_id", sa.Integer(), sa.ForeignKey("roles.id"), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )

    op.create_table(
        "template_fields",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("template_id", sa.Integer(), sa.ForeignKey("templates.id", ondelete="CASCADE"), nullable=False),
        sa.Column("key", sa.String(length=80), nullable=False),
        sa.Column("label", sa.String(length=180), nullable=False),
        sa.Column("field_type", field_type_enum, nullable=False),
        sa.Column("required", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("is_critical", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("options_json", sa.JSON(), nullable=True),
        sa.Column("validation_json", sa.JSON(), nullable=True),
        sa.Column("order_index", sa.Integer(), nullable=False, server_default="0"),
        sa.UniqueConstraint("template_id", "key", name="uq_template_field_key"),
    )

    op.create_table(
        "runs",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("template_id", sa.Integer(), sa.ForeignKey("templates.id"), nullable=False),
        sa.Column("sector_id", sa.Integer(), sa.ForeignKey("sectors.id"), nullable=True),
        sa.Column("executed_by_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("shift", shift_enum, nullable=True),
        sa.Column("run_date", sa.Date(), nullable=False),
        sa.Column("status", run_status_enum, nullable=False, server_default="completed"),
        sa.Column("corrective_action_summary", sa.Text(), nullable=True),
        sa.Column("has_nonconformity", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("submitted_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )

    op.create_table(
        "nonconformities",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("template_id", sa.Integer(), sa.ForeignKey("templates.id"), nullable=True),
        sa.Column("run_id", sa.Integer(), sa.ForeignKey("runs.id"), nullable=True),
        sa.Column("sector_id", sa.Integer(), sa.ForeignKey("sectors.id"), nullable=True),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("corrective_action", sa.Text(), nullable=True),
        sa.Column("status", nc_status_enum, nullable=False, server_default="open"),
        sa.Column("severity", nc_severity_enum, nullable=False, server_default="medium"),
        sa.Column("responsible_user_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=True),
        sa.Column("due_date", sa.Date(), nullable=True),
        sa.Column("opened_by_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=True),
        sa.Column("closed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )

    op.create_table(
        "attachments",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("run_id", sa.Integer(), sa.ForeignKey("runs.id", ondelete="CASCADE"), nullable=True),
        sa.Column("nonconformity_id", sa.Integer(), sa.ForeignKey("nonconformities.id", ondelete="CASCADE"), nullable=True),
        sa.Column("original_filename", sa.String(length=255), nullable=False),
        sa.Column("stored_path", sa.String(length=255), nullable=False),
        sa.Column("mime_type", sa.String(length=120), nullable=True),
        sa.Column("uploaded_by_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )

    op.create_table(
        "equipments",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(length=180), nullable=False),
        sa.Column("category", equipment_category_enum, nullable=False),
        sa.Column("sector_id", sa.Integer(), sa.ForeignKey("sectors.id"), nullable=True),
        sa.Column("ideal_min_c", sa.Float(), nullable=True),
        sa.Column("ideal_max_c", sa.Float(), nullable=True),
    )

    op.create_table(
        "run_items",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("run_id", sa.Integer(), sa.ForeignKey("runs.id", ondelete="CASCADE"), nullable=False),
        sa.Column("field_id", sa.Integer(), sa.ForeignKey("template_fields.id"), nullable=True),
        sa.Column("field_key", sa.String(length=80), nullable=False),
        sa.Column("value_json", sa.JSON(), nullable=True),
        sa.Column("is_nonconformity", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("note", sa.Text(), nullable=True),
    )

    op.create_table(
        "equipment_temperature_logs",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("equipment_id", sa.Integer(), sa.ForeignKey("equipments.id"), nullable=False),
        sa.Column("run_id", sa.Integer(), sa.ForeignKey("runs.id"), nullable=True),
        sa.Column("shift", shift_enum, nullable=True),
        sa.Column("logged_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("temperature_c", sa.Float(), nullable=False),
        sa.Column("corrective_action", sa.Text(), nullable=True),
        sa.Column("responsible_user_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("nonconformity_id", sa.Integer(), sa.ForeignKey("nonconformities.id"), nullable=True),
    )

    op.create_table(
        "buffet_temperature_logs",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("run_id", sa.Integer(), sa.ForeignKey("runs.id"), nullable=True),
        sa.Column("product", sa.String(length=180), nullable=False),
        sa.Column("equipment_name", sa.String(length=180), nullable=True),
        sa.Column("product_temp_c", sa.Float(), nullable=False),
        sa.Column("equipment_temp_c", sa.Float(), nullable=True),
        sa.Column("reference_temp_c", sa.Float(), nullable=True),
        sa.Column("corrective_action_code", sa.String(length=20), nullable=True),
        sa.Column("responsible_user_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("logged_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("nonconformity_id", sa.Integer(), sa.ForeignKey("nonconformities.id"), nullable=True),
    )

    op.create_table(
        "receiving_logs",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("run_id", sa.Integer(), sa.ForeignKey("runs.id"), nullable=True),
        sa.Column("log_date", sa.Date(), nullable=False),
        sa.Column("product_type", sa.String(length=120), nullable=True),
        sa.Column("product", sa.String(length=180), nullable=False),
        sa.Column("supplier", sa.String(length=180), nullable=False),
        sa.Column("invoice_number", sa.String(length=120), nullable=True),
        sa.Column("batch_or_manufacture", sa.String(length=120), nullable=True),
        sa.Column("expiration_date", sa.Date(), nullable=True),
        sa.Column("sif", sa.String(length=120), nullable=True),
        sa.Column("temperature_c", sa.Float(), nullable=True),
        sa.Column("transport_status", conformity_status_enum, nullable=False),
        sa.Column("sensory_status", conformity_status_enum, nullable=False),
        sa.Column("packaging_status", conformity_status_enum, nullable=False),
        sa.Column("corrective_action", sa.Text(), nullable=True),
        sa.Column("receiver_user_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("nonconformity_id", sa.Integer(), sa.ForeignKey("nonconformities.id"), nullable=True),
    )

    op.create_table(
        "cleaning_logs",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("run_id", sa.Integer(), sa.ForeignKey("runs.id"), nullable=True),
        sa.Column("cleaning_type", cleaning_type_enum, nullable=False),
        sa.Column("area", sa.String(length=180), nullable=False),
        sa.Column("item_name", sa.String(length=180), nullable=False),
        sa.Column("status", conformity_status_enum, nullable=False),
        sa.Column("product_used", sa.String(length=180), nullable=True),
        sa.Column("responsible_user_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("supervisor_name", sa.String(length=180), nullable=True),
        sa.Column("logged_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("nonconformity_id", sa.Integer(), sa.ForeignKey("nonconformities.id"), nullable=True),
    )


def downgrade() -> None:
    op.drop_table("cleaning_logs")
    op.drop_table("receiving_logs")
    op.drop_table("buffet_temperature_logs")
    op.drop_table("equipment_temperature_logs")
    op.drop_table("run_items")
    op.drop_table("equipments")
    op.drop_table("attachments")
    op.drop_table("nonconformities")
    op.drop_table("runs")
    op.drop_table("template_fields")
    op.drop_table("users")
    op.drop_table("templates")
    op.drop_table("sectors")
    op.drop_table("roles")

    conformity_status_enum.drop(op.get_bind(), checkfirst=True)
    cleaning_type_enum.drop(op.get_bind(), checkfirst=True)
    equipment_category_enum.drop(op.get_bind(), checkfirst=True)
    nc_severity_enum.drop(op.get_bind(), checkfirst=True)
    nc_status_enum.drop(op.get_bind(), checkfirst=True)
    run_status_enum.drop(op.get_bind(), checkfirst=True)
    shift_enum.drop(op.get_bind(), checkfirst=True)
    field_type_enum.drop(op.get_bind(), checkfirst=True)
    template_frequency_enum.drop(op.get_bind(), checkfirst=True)
    role_enum.drop(op.get_bind(), checkfirst=True)
