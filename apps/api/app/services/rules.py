from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from app.models import Template, TemplateField


@dataclass
class RuleIssue:
    field_key: str
    message: str
    critical: bool = False


def _is_empty(value: Any) -> bool:
    if value is None:
        return True
    if isinstance(value, str):
        return not value.strip()
    if isinstance(value, (list, dict)):
        return len(value) == 0
    return False


def _as_float(value: Any) -> float | None:
    if value is None:
        return None
    if isinstance(value, bool):
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _is_nonconforming_value(value: Any) -> bool:
    if isinstance(value, str):
        return value.strip().upper() in {"NC", "NOK", "NAO", "NÃO"}
    if isinstance(value, bool):
        return value is False
    if isinstance(value, dict):
        status = str(value.get("status", "")).upper()
        return status in {"NC", "NOK", "FALSE"}
    return False


def _apply_receiving_temperature_rule(items_by_key: dict[str, Any], issues: list[RuleIssue]) -> bool:
    max_by_product_type = {
        "congelados": -12.0,
        "pescados": 3.0,
        "carnes": 7.0,
        "alimentos_prontos_com_carnes_e_pescados_crus": 5.0,
        "demais_produtos": 10.0,
        "panificacao_confeitaria_refrigerada": 5.0,
    }
    product_type = str(items_by_key.get("product_type", "")).strip()
    temp = _as_float(items_by_key.get("temperature_c"))
    if not product_type or temp is None:
        return False

    max_temp = max_by_product_type.get(product_type)
    if max_temp is None:
        return False

    if temp > max_temp:
        issues.append(
            RuleIssue(
                field_key="temperature_c",
                message=f"Temperatura acima do limite para {product_type} ({max_temp}°C)",
                critical=True,
            )
        )
        return True
    return False


def _apply_equipment_temperature_rule(items_by_key: dict[str, Any], issues: list[RuleIssue]) -> bool:
    category = str(items_by_key.get("equipment_category", "")).strip()
    temp = _as_float(items_by_key.get("temperature_c"))
    if not category or temp is None:
        return False

    if category == "refrigerated":
        if temp > 8:
            issues.append(
                RuleIssue(field_key="temperature_c", message="Temperatura crítica para refrigerado (> 8°C)", critical=True)
            )
            return True
        if 5 <= temp <= 8:
            issues.append(
                RuleIssue(
                    field_key="temperature_c",
                    message="Faixa de variação aceitável (5°C a 8°C). Reavaliar no próximo turno.",
                    critical=False,
                )
            )
        return False

    if category == "freezer":
        # TODO: fonte ANEXO 2 tem ambiguidade textual sobre comparação com -13°C.
        if temp > -13:
            issues.append(
                RuleIssue(field_key="temperature_c", message="Temperatura crítica para freezer (> -13°C)", critical=True)
            )
            return True
        if -17 <= temp <= -14:
            issues.append(
                RuleIssue(
                    field_key="temperature_c",
                    message="Faixa de variação aceitável (-17°C a -14°C). Reavaliar no próximo turno.",
                    critical=False,
                )
            )
        return False

    if category == "hot":
        if temp <= 80:
            issues.append(
                RuleIssue(field_key="temperature_c", message="Temperatura crítica para equipamento quente (<= 80°C)", critical=True)
            )
            return True
        return False

    return False


def _apply_buffet_temperature_rule(items_by_key: dict[str, Any], issues: list[RuleIssue]) -> bool:
    product_type = str(items_by_key.get("product_type", "")).strip()
    product_temp = _as_float(items_by_key.get("product_temp_c"))
    exposure_hours = _as_float(items_by_key.get("exposure_hours"))
    if not product_type or product_temp is None:
        return False

    if product_type == "hot":
        if product_temp < 60:
            issues.append(
                RuleIssue(field_key="product_temp_c", message="Temperatura crítica: alimento quente abaixo de 60°C", critical=True)
            )
            return True
        if exposure_hours is not None and exposure_hours > 6:
            issues.append(
                RuleIssue(field_key="exposure_hours", message="Tempo de exposição quente acima de 6h", critical=True)
            )
            return True
        return False

    if product_type == "cold":
        if product_temp > 21:
            issues.append(
                RuleIssue(field_key="product_temp_c", message="Temperatura crítica: alimento frio acima de 21°C", critical=True)
            )
            return True
        if exposure_hours is not None and product_temp <= 10 and exposure_hours > 4:
            issues.append(
                RuleIssue(field_key="exposure_hours", message="Tempo de exposição frio acima de 4h", critical=True)
            )
            return True
        if exposure_hours is not None and 10 < product_temp <= 21 and exposure_hours > 2:
            issues.append(
                RuleIssue(field_key="exposure_hours", message="Tempo de exposição (10°C-21°C) acima de 2h", critical=True)
            )
            return True
        return False

    if product_type == "raw_meat_or_fish":
        if product_temp > 5:
            issues.append(
                RuleIssue(field_key="product_temp_c", message="Temperatura crítica para preparo cru acima de 5°C", critical=True)
            )
            return True
        if exposure_hours is not None and exposure_hours > 2:
            issues.append(
                RuleIssue(field_key="exposure_hours", message="Tempo de exposição de preparo cru acima de 2h", critical=True)
            )
            return True
        return False

    return False


def evaluate_run_payload(
    template: Template,
    fields_by_key: dict[str, TemplateField],
    items_by_key: dict[str, Any],
    explicit_nonconformity_keys: set[str] | None = None,
) -> tuple[list[RuleIssue], bool, bool]:
    issues: list[RuleIssue] = []
    open_nc = False
    requires_corrective_action = False
    explicit_nonconformity_keys = explicit_nonconformity_keys or set()

    for field in template.fields:
        value = items_by_key.get(field.key)

        if field.required and _is_empty(value):
            issues.append(RuleIssue(field_key=field.key, message="Campo obrigatório não informado", critical=False))

        if field.is_critical and (_is_nonconforming_value(value) or field.key in explicit_nonconformity_keys):
            issues.append(
                RuleIssue(
                    field_key=field.key,
                    message="Item crítico não conforme",
                    critical=True,
                )
            )
            open_nc = True
            requires_corrective_action = True

        value_float = _as_float(value)
        validation = field.validation_json or {}
        if value_float is None:
            continue

        min_value = validation.get("min")
        max_value = validation.get("max")
        critical_min = validation.get("critical_min")
        critical_max = validation.get("critical_max")

        if min_value is not None and value_float < float(min_value):
            issues.append(
                RuleIssue(field_key=field.key, message=f"Valor abaixo do mínimo permitido ({min_value})", critical=False)
            )

        if max_value is not None and value_float > float(max_value):
            issues.append(
                RuleIssue(field_key=field.key, message=f"Valor acima do máximo permitido ({max_value})", critical=False)
            )

        if critical_min is not None and value_float < float(critical_min):
            issues.append(
                RuleIssue(field_key=field.key, message=f"Temperatura crítica abaixo de {critical_min}°C", critical=True)
            )
            open_nc = True
            requires_corrective_action = True

        if critical_max is not None and value_float > float(critical_max):
            issues.append(
                RuleIssue(field_key=field.key, message=f"Temperatura crítica acima de {critical_max}°C", critical=True)
            )
            open_nc = True
            requires_corrective_action = True

    if template.key == "oil_quality":
        strip_value = items_by_key.get("strip_percentage")
        if _is_empty(strip_value):
            issues.append(
                RuleIssue(
                    field_key="strip_percentage",
                    message="Registro da fita do óleo é obrigatório conforme frequência de 3 dias",
                    critical=False,
                )
            )

    if template.key == "receiving_traceability":
        if _apply_receiving_temperature_rule(items_by_key, issues):
            open_nc = True
            requires_corrective_action = True

    if template.key == "equipment_temperature":
        if _apply_equipment_temperature_rule(items_by_key, issues):
            open_nc = True
            requires_corrective_action = True

    if template.key == "breakfast_buffet":
        if _apply_buffet_temperature_rule(items_by_key, issues):
            open_nc = True
            requires_corrective_action = True

    return issues, open_nc, requires_corrective_action


def build_nonconformity_description(template_name: str, issues: list[RuleIssue]) -> str:
    critical_messages = [f"{issue.field_key}: {issue.message}" for issue in issues if issue.critical]
    if not critical_messages:
        critical_messages = [f"{issue.field_key}: {issue.message}" for issue in issues]
    details = "; ".join(critical_messages)[:1500]
    return f"Não conformidade automática no template '{template_name}'. {details}".strip()
