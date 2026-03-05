from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import FieldType, Template, TemplateField, TemplateFrequency


def _options(values: list[str]) -> list[dict[str, str]]:
    return [{"value": value, "label": value} for value in values]


TEMPLATE_DEFINITIONS = [
    {
        "key": "receiving_traceability",
        "name": "Recebimento / Rastreabilidade",
        "description": "ANEXO 1 - Rastreabilidade de recebimento",
        "frequency": TemplateFrequency.on_receiving,
        "fields": [
            {"key": "date", "label": "Data", "field_type": FieldType.date, "required": True, "order_index": 1},
            {
                "key": "product_type",
                "label": "Tipo de produto",
                "field_type": FieldType.select,
                "required": True,
                "options_json": _options(
                    [
                        "congelados",
                        "pescados",
                        "carnes",
                        "alimentos_prontos_com_carnes_e_pescados_crus",
                        "demais_produtos",
                        "panificacao_confeitaria_refrigerada",
                    ]
                ),
                "order_index": 2,
            },
            {"key": "product", "label": "Produto", "field_type": FieldType.text, "required": True, "order_index": 3},
            {"key": "supplier", "label": "Fornecedor", "field_type": FieldType.text, "required": True, "order_index": 4},
            {"key": "invoice_number", "label": "Nota Fiscal", "field_type": FieldType.text, "required": False, "order_index": 5},
            {
                "key": "batch_or_manufacture",
                "label": "Lote ou Data de Fabricação",
                "field_type": FieldType.text,
                "required": False,
                "order_index": 6,
            },
            {
                "key": "expiration_date",
                "label": "Data de Validade",
                "field_type": FieldType.date,
                "required": False,
                "order_index": 7,
            },
            {"key": "sif", "label": "SIF", "field_type": FieldType.text, "required": False, "order_index": 8},
            {
                "key": "temperature_c",
                "label": "Temperatura (°C)",
                "field_type": FieldType.number,
                "required": True,
                "validation_json": {"min": -40, "max": 120},
                "order_index": 9,
            },
            {
                "key": "transport_status",
                "label": "Condição de Transporte/Entregador",
                "field_type": FieldType.select,
                "required": True,
                "is_critical": True,
                "options_json": _options(["C", "NC"]),
                "order_index": 10,
            },
            {
                "key": "sensory_status",
                "label": "Aspecto Sensorial",
                "field_type": FieldType.select,
                "required": True,
                "is_critical": True,
                "options_json": _options(["C", "NC"]),
                "order_index": 11,
            },
            {
                "key": "packaging_status",
                "label": "Condição da Embalagem",
                "field_type": FieldType.select,
                "required": True,
                "is_critical": True,
                "options_json": _options(["C", "NC"]),
                "order_index": 12,
            },
            {
                "key": "corrective_action",
                "label": "Ação corretiva",
                "field_type": FieldType.textarea,
                "required": False,
                "order_index": 13,
            },
            {
                "key": "receiver_name",
                "label": "Responsável pelo recebimento",
                "field_type": FieldType.text,
                "required": True,
                "order_index": 14,
            },
        ],
    },
    {
        "key": "equipment_temperature",
        "name": "Temperatura de Equipamentos",
        "description": "ANEXO 2 - Registro por turno (manhã/tarde)",
        "frequency": TemplateFrequency.daily,
        "fields": [
            {"key": "date", "label": "Data", "field_type": FieldType.date, "required": True, "order_index": 1},
            {
                "key": "equipment_name",
                "label": "Equipamento",
                "field_type": FieldType.text,
                "required": True,
                "order_index": 2,
            },
            {
                "key": "equipment_category",
                "label": "Categoria",
                "field_type": FieldType.select,
                "required": True,
                "options_json": _options(["refrigerated", "freezer", "hot"]),
                "order_index": 3,
            },
            {
                "key": "temperature_c",
                "label": "Temperatura (°C)",
                "field_type": FieldType.number,
                "required": True,
                "is_critical": True,
                "validation_json": {"min": -40, "max": 140},
                "order_index": 4,
            },
            {
                "key": "corrective_action",
                "label": "Ação corretiva",
                "field_type": FieldType.textarea,
                "required": False,
                "order_index": 5,
            },
            {
                "key": "responsible_name",
                "label": "Responsável",
                "field_type": FieldType.text,
                "required": True,
                "order_index": 6,
            },
        ],
    },
    {
        "key": "hortifruti_sanitization",
        "name": "Higienização de Hortifruti",
        "description": "ANEXO 3",
        "frequency": TemplateFrequency.per_operation,
        "fields": [
            {"key": "date", "label": "Data", "field_type": FieldType.date, "required": True, "order_index": 1},
            {"key": "hortifruti", "label": "Hortifruti", "field_type": FieldType.text, "required": True, "order_index": 2},
            {
                "key": "product_used",
                "label": "Produto utilizado",
                "field_type": FieldType.text,
                "required": True,
                "order_index": 3,
            },
            {
                "key": "start_time",
                "label": "Início do processo",
                "field_type": FieldType.time,
                "required": True,
                "order_index": 4,
            },
            {
                "key": "end_time",
                "label": "Término do processo",
                "field_type": FieldType.time,
                "required": True,
                "order_index": 5,
            },
            {
                "key": "responsible_name",
                "label": "Responsável",
                "field_type": FieldType.text,
                "required": True,
                "order_index": 6,
            },
        ],
    },
    {
        "key": "daily_cleaning_almox",
        "name": "Limpeza Diária - Almox",
        "description": "ANEXO 3.1 - Almoxarifado",
        "frequency": TemplateFrequency.daily,
        "fields": [
            {"key": "date", "label": "Data", "field_type": FieldType.date, "required": True, "order_index": 1},
            {
                "key": "item_statuses",
                "label": "Itens higienizados",
                "field_type": FieldType.checklist,
                "required": True,
                "is_critical": True,
                "options_json": [
                    "Prateleiras",
                    "Paredes",
                    "Piso",
                    "Lixeiras",
                    "Pallets",
                    "Porta",
                    "Rodapés",
                ],
                "order_index": 2,
            },
            {
                "key": "action_plan",
                "label": "Plano de ação para não-conformidades",
                "field_type": FieldType.textarea,
                "required": False,
                "order_index": 3,
            },
            {
                "key": "responsible_name",
                "label": "Responsável",
                "field_type": FieldType.text,
                "required": True,
                "order_index": 4,
            },
            {
                "key": "supervision_name",
                "label": "Supervisão",
                "field_type": FieldType.text,
                "required": True,
                "order_index": 5,
            },
        ],
    },
    {
        "key": "daily_cleaning_cold_kitchen",
        "name": "Limpeza Diária - Área de Louças/Cozinha Fria",
        "description": "ANEXO 3.1 - Área de louças / Gard Manger",
        "frequency": TemplateFrequency.daily,
        "fields": [
            {"key": "date", "label": "Data", "field_type": FieldType.date, "required": True, "order_index": 1},
            {
                "key": "item_statuses",
                "label": "Itens higienizados",
                "field_type": FieldType.checklist,
                "required": True,
                "is_critical": True,
                "options_json": [
                    "Bancadas e prateleiras",
                    "Pias de pre preparo",
                    "Pia de lavagem das mãos",
                    "Balança",
                    "Batedeira",
                    "Liquidificador",
                    "Cortador de legumes",
                    "Geladeira",
                    "Utensílios de preparo",
                    "Lixeiras",
                    "Pisos e ralos",
                ],
                "order_index": 2,
            },
            {
                "key": "action_plan",
                "label": "Plano de ação para não-conformidades",
                "field_type": FieldType.textarea,
                "required": False,
                "order_index": 3,
            },
            {
                "key": "responsible_name",
                "label": "Responsável",
                "field_type": FieldType.text,
                "required": True,
                "order_index": 4,
            },
            {
                "key": "supervision_name",
                "label": "Supervisão",
                "field_type": FieldType.text,
                "required": True,
                "order_index": 5,
            },
        ],
    },
    {
        "key": "weekly_cleaning_almox",
        "name": "Limpeza Semanal - Almox",
        "description": "ANEXO 3.2 - Almoxarifado",
        "frequency": TemplateFrequency.weekly,
        "fields": [
            {"key": "date", "label": "Data", "field_type": FieldType.date, "required": True, "order_index": 1},
            {
                "key": "week_reference",
                "label": "Semana de referência",
                "field_type": FieldType.text,
                "required": True,
                "order_index": 2,
            },
            {
                "key": "item_name",
                "label": "Item limpo",
                "field_type": FieldType.select,
                "required": True,
                "options_json": _options(
                    [
                        "Caixas plásticas",
                        "Prateleiras",
                        "Lixeiras",
                        "Piso, paredes e teto",
                        "Estrados",
                    ]
                ),
                "order_index": 3,
            },
            {
                "key": "product_used",
                "label": "Produto utilizado",
                "field_type": FieldType.text,
                "required": True,
                "order_index": 4,
            },
            {
                "key": "status",
                "label": "Status",
                "field_type": FieldType.select,
                "required": True,
                "is_critical": True,
                "options_json": _options(["C", "NC"]),
                "order_index": 5,
            },
            {
                "key": "action_plan",
                "label": "Plano de ação para não-conformidades",
                "field_type": FieldType.textarea,
                "required": False,
                "order_index": 6,
            },
            {
                "key": "responsible_name",
                "label": "Responsável",
                "field_type": FieldType.text,
                "required": True,
                "order_index": 7,
            },
            {
                "key": "supervisor_approval",
                "label": "Visto supervisor",
                "field_type": FieldType.text,
                "required": True,
                "order_index": 8,
            },
        ],
    },
    {
        "key": "weekly_cleaning_bar_restaurant",
        "name": "Limpeza Semanal - Bar e Restaurante",
        "description": "ANEXO 3.2 - Bar e restaurante",
        "frequency": TemplateFrequency.weekly,
        "fields": [
            {"key": "date", "label": "Data", "field_type": FieldType.date, "required": True, "order_index": 1},
            {
                "key": "week_reference",
                "label": "Semana de referência",
                "field_type": FieldType.text,
                "required": True,
                "order_index": 2,
            },
            {
                "key": "item_name",
                "label": "Item limpo",
                "field_type": FieldType.select,
                "required": True,
                "options_json": _options(
                    [
                        "Geladeiras",
                        "Armários",
                        "Caixas de alimentos",
                        "Pia de lavagem",
                        "Prateleiras e bancadas",
                        "Lixeiras",
                        "Piso, paredes e teto",
                        "Microondas",
                        "Máquina de café e nespresso",
                        "Placa de indução",
                        "Pista fria",
                    ]
                ),
                "order_index": 3,
            },
            {
                "key": "product_used",
                "label": "Produto utilizado",
                "field_type": FieldType.text,
                "required": True,
                "order_index": 4,
            },
            {
                "key": "status",
                "label": "Status",
                "field_type": FieldType.select,
                "required": True,
                "is_critical": True,
                "options_json": _options(["C", "NC"]),
                "order_index": 5,
            },
            {
                "key": "action_plan",
                "label": "Plano de ação para não-conformidades",
                "field_type": FieldType.textarea,
                "required": False,
                "order_index": 6,
            },
            {
                "key": "responsible_name",
                "label": "Responsável",
                "field_type": FieldType.text,
                "required": True,
                "order_index": 7,
            },
            {
                "key": "supervisor_approval",
                "label": "Visto supervisor",
                "field_type": FieldType.text,
                "required": True,
                "order_index": 8,
            },
        ],
    },
    {
        "key": "oil_quality",
        "name": "Qualidade do Óleo",
        "description": "ANEXO 4 - Temperatura diária e fita a cada 3 dias",
        "frequency": TemplateFrequency.daily,
        "fields": [
            {"key": "date", "label": "Data", "field_type": FieldType.date, "required": True, "order_index": 1},
            {
                "key": "strip_percentage",
                "label": "% da fita do óleo",
                "field_type": FieldType.number,
                "required": True,
                "validation_json": {"min": 0, "max": 100},
                "order_index": 2,
            },
            {
                "key": "temperature_c",
                "label": "Temperatura (°C)",
                "field_type": FieldType.number,
                "required": True,
                "is_critical": True,
                "validation_json": {"critical_max": 180},
                "order_index": 3,
            },
            {
                "key": "responsible_name",
                "label": "Responsável",
                "field_type": FieldType.text,
                "required": True,
                "order_index": 4,
            },
            {
                "key": "observation",
                "label": "Observação",
                "field_type": FieldType.textarea,
                "required": False,
                "order_index": 5,
            },
        ],
    },
    {
        "key": "breakfast_buffet",
        "name": "Buffet Café da Manhã",
        "description": "ANEXO 7 - Controle de amostras e temperatura",
        "frequency": TemplateFrequency.daily,
        "fields": [
            {"key": "date", "label": "Data", "field_type": FieldType.date, "required": True, "order_index": 1},
            {"key": "product", "label": "Produto", "field_type": FieldType.text, "required": True, "order_index": 2},
            {
                "key": "product_type",
                "label": "Tipo de produto",
                "field_type": FieldType.select,
                "required": True,
                "options_json": _options(["hot", "cold", "raw_meat_or_fish"]),
                "order_index": 3,
            },
            {
                "key": "product_temp_c",
                "label": "T°C Produto",
                "field_type": FieldType.number,
                "required": True,
                "is_critical": True,
                "validation_json": {"min": -10, "max": 120},
                "order_index": 4,
            },
            {
                "key": "equipment_name",
                "label": "Equipamento",
                "field_type": FieldType.text,
                "required": False,
                "order_index": 5,
            },
            {
                "key": "equipment_temp_c",
                "label": "T°C Equipamento",
                "field_type": FieldType.number,
                "required": False,
                "order_index": 6,
            },
            {
                "key": "reference_temp_c",
                "label": "T°C Referência",
                "field_type": FieldType.number,
                "required": False,
                "order_index": 7,
            },
            {
                "key": "exposure_hours",
                "label": "Horas de exposição",
                "field_type": FieldType.number,
                "required": False,
                "order_index": 8,
            },
            {
                "key": "corrective_action_code",
                "label": "Ação corretiva",
                "field_type": FieldType.select,
                "required": False,
                "options_json": [
                    {"value": "1", "label": "1 - Exposto por menos de 1 hora"},
                    {"value": "2", "label": "2 - Exposto por menos de 2 horas"},
                    {"value": "3", "label": "3 - Alimento descartado"},
                ],
                "order_index": 9,
            },
            {
                "key": "responsible_name",
                "label": "Responsável pela verificação",
                "field_type": FieldType.text,
                "required": True,
                "order_index": 10,
            },
        ],
    },
]


def seed_default_templates(db: Session) -> tuple[int, int]:
    created = 0
    updated = 0

    for definition in TEMPLATE_DEFINITIONS:
        template = db.scalar(select(Template).where(Template.key == definition["key"]))
        if template is None:
            template = Template(
                key=definition["key"],
                name=definition["name"],
                description=definition.get("description"),
                frequency=definition["frequency"],
                is_active=True,
            )
            db.add(template)
            db.flush()
            created += 1
        else:
            template.name = definition["name"]
            template.description = definition.get("description")
            template.frequency = definition["frequency"]
            template.is_active = True
            updated += 1

        existing_fields = {field.key: field for field in template.fields}
        incoming_keys = set()

        for field_def in definition["fields"]:
            incoming_keys.add(field_def["key"])
            field = existing_fields.get(field_def["key"])
            if field is None:
                field = TemplateField(template_id=template.id, **field_def)
                db.add(field)
                continue

            field.label = field_def["label"]
            field.field_type = field_def["field_type"]
            field.required = field_def.get("required", False)
            field.is_critical = field_def.get("is_critical", False)
            field.options_json = field_def.get("options_json")
            field.validation_json = field_def.get("validation_json")
            field.order_index = field_def.get("order_index", 0)

        for key, field in existing_fields.items():
            if key not in incoming_keys:
                db.delete(field)

    return created, updated
