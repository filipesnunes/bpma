from app.models import FieldType, Template, TemplateField, TemplateFrequency
from app.services.rules import evaluate_run_payload


def _template(key: str, fields: list[TemplateField]) -> Template:
    template = Template(key=key, name=key, frequency=TemplateFrequency.daily)
    template.fields = fields
    return template


def test_open_nc_for_critical_nonconforming_item() -> None:
    field = TemplateField(
        key="transport_status",
        label="Status transporte",
        field_type=FieldType.select,
        required=True,
        is_critical=True,
        options_json=[{"value": "C", "label": "C"}, {"value": "NC", "label": "NC"}],
        order_index=1,
    )
    template = _template("receiving_traceability", [field])

    issues, open_nc, requires_corrective = evaluate_run_payload(
        template=template,
        fields_by_key={"transport_status": field},
        items_by_key={"transport_status": "NC"},
    )

    assert open_nc is True
    assert requires_corrective is True
    assert any(issue.critical for issue in issues)


def test_open_nc_for_oil_temperature_over_180() -> None:
    field = TemplateField(
        key="temperature_c",
        label="Temperatura",
        field_type=FieldType.number,
        required=True,
        is_critical=True,
        validation_json={"critical_max": 180},
        order_index=1,
    )
    template = _template("oil_quality", [field])

    issues, open_nc, requires_corrective = evaluate_run_payload(
        template=template,
        fields_by_key={"temperature_c": field},
        items_by_key={"temperature_c": 185, "strip_percentage": 25},
    )

    assert open_nc is True
    assert requires_corrective is True
    assert any("acima" in issue.message for issue in issues)


def test_open_nc_for_refrigerated_equipment_above_8() -> None:
    field = TemplateField(
        key="temperature_c",
        label="Temperatura",
        field_type=FieldType.number,
        required=True,
        is_critical=True,
        order_index=1,
    )
    template = _template("equipment_temperature", [field])

    issues, open_nc, requires_corrective = evaluate_run_payload(
        template=template,
        fields_by_key={"temperature_c": field},
        items_by_key={"equipment_category": "refrigerated", "temperature_c": 9.2},
    )

    assert open_nc is True
    assert requires_corrective is True
    assert any(issue.field_key == "temperature_c" and issue.critical for issue in issues)
