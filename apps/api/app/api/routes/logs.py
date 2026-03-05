from datetime import date, timedelta

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models import (
    BuffetTemperatureLog,
    CleaningLog,
    ConformityStatus,
    Equipment,
    EquipmentCategory,
    EquipmentTemperatureLog,
    NonConformity,
    NonConformitySeverity,
    ReceivingLog,
    User,
)
from app.schemas.logs import (
    BuffetTemperatureLogCreate,
    BuffetTemperatureLogRead,
    CleaningLogCreate,
    CleaningLogRead,
    EquipmentTemperatureLogCreate,
    EquipmentTemperatureLogRead,
    ReceivingLogCreate,
    ReceivingLogRead,
)

router = APIRouter()


def _open_nc(
    db: Session,
    current_user: User,
    description: str,
    corrective_action: str | None,
) -> NonConformity:
    nc = NonConformity(
        description=description,
        corrective_action=corrective_action,
        severity=NonConformitySeverity.high,
        responsible_user_id=current_user.id,
        due_date=date.today() + timedelta(days=1),
        opened_by_id=current_user.id,
    )
    db.add(nc)
    db.flush()
    return nc


@router.post("/equipment-temperature", response_model=EquipmentTemperatureLogRead, status_code=status.HTTP_201_CREATED)
def create_equipment_log(
    payload: EquipmentTemperatureLogCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> EquipmentTemperatureLogRead:
    equipment = db.get(Equipment, payload.equipment_id)
    if equipment is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Equipamento não encontrado")

    nonconformity_id = None
    if equipment.category == EquipmentCategory.refrigerated and payload.temperature_c > 8:
        nc = _open_nc(
            db,
            current_user,
            description=f"Temperatura crítica em equipamento refrigerado ({payload.temperature_c}°C)",
            corrective_action=payload.corrective_action,
        )
        nonconformity_id = nc.id
    elif equipment.category == EquipmentCategory.freezer and payload.temperature_c > -13:
        nc = _open_nc(
            db,
            current_user,
            description=f"Temperatura crítica em freezer ({payload.temperature_c}°C)",
            corrective_action=payload.corrective_action,
        )
        nonconformity_id = nc.id
    elif equipment.category == EquipmentCategory.hot and payload.temperature_c <= 80:
        nc = _open_nc(
            db,
            current_user,
            description=f"Temperatura crítica em equipamento quente ({payload.temperature_c}°C)",
            corrective_action=payload.corrective_action,
        )
        nonconformity_id = nc.id

    log = EquipmentTemperatureLog(
        equipment_id=payload.equipment_id,
        run_id=payload.run_id,
        shift=payload.shift,
        temperature_c=payload.temperature_c,
        corrective_action=payload.corrective_action,
        responsible_user_id=current_user.id,
        nonconformity_id=nonconformity_id,
    )
    db.add(log)
    db.commit()
    db.refresh(log)
    return EquipmentTemperatureLogRead.model_validate(log)


@router.get("/equipment-temperature", response_model=list[EquipmentTemperatureLogRead])
def list_equipment_logs(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> list[EquipmentTemperatureLogRead]:
    logs = db.scalars(select(EquipmentTemperatureLog).order_by(EquipmentTemperatureLog.logged_at.desc())).all()
    return [EquipmentTemperatureLogRead.model_validate(log) for log in logs]


@router.post("/buffet-temperature", response_model=BuffetTemperatureLogRead, status_code=status.HTTP_201_CREATED)
def create_buffet_log(
    payload: BuffetTemperatureLogCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> BuffetTemperatureLogRead:
    nonconformity_id = None
    product_type = "hot" if payload.product_temp_c >= 30 else "cold"

    critical = False
    message = None
    if product_type == "hot" and payload.product_temp_c < 60:
        critical = True
        message = f"Buffet quente abaixo de 60°C ({payload.product_temp_c}°C)"
    elif product_type == "cold" and payload.product_temp_c > 21:
        critical = True
        message = f"Buffet frio acima de 21°C ({payload.product_temp_c}°C)"

    if critical:
        nc = _open_nc(db, current_user, description=message or "NC buffet", corrective_action=payload.corrective_action_code)
        nonconformity_id = nc.id

    log = BuffetTemperatureLog(
        run_id=payload.run_id,
        product=payload.product,
        equipment_name=payload.equipment_name,
        product_temp_c=payload.product_temp_c,
        equipment_temp_c=payload.equipment_temp_c,
        reference_temp_c=payload.reference_temp_c,
        corrective_action_code=payload.corrective_action_code,
        responsible_user_id=current_user.id,
        nonconformity_id=nonconformity_id,
    )
    db.add(log)
    db.commit()
    db.refresh(log)
    return BuffetTemperatureLogRead.model_validate(log)


@router.get("/buffet-temperature", response_model=list[BuffetTemperatureLogRead])
def list_buffet_logs(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> list[BuffetTemperatureLogRead]:
    logs = db.scalars(select(BuffetTemperatureLog).order_by(BuffetTemperatureLog.logged_at.desc())).all()
    return [BuffetTemperatureLogRead.model_validate(log) for log in logs]


@router.post("/receiving", response_model=ReceivingLogRead, status_code=status.HTTP_201_CREATED)
def create_receiving_log(
    payload: ReceivingLogCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ReceivingLogRead:
    nc: NonConformity | None = None

    temp_limits = {
        "congelados": -12,
        "pescados": 3,
        "carnes": 7,
        "alimentos_prontos_com_carnes_e_pescados_crus": 5,
        "demais_produtos": 10,
        "panificacao_confeitaria_refrigerada": 5,
    }

    if (
        payload.transport_status == ConformityStatus.NC
        or payload.sensory_status == ConformityStatus.NC
        or payload.packaging_status == ConformityStatus.NC
    ):
        nc = _open_nc(
            db,
            current_user,
            description=f"Não conformidade no recebimento do produto {payload.product}",
            corrective_action=payload.corrective_action,
        )

    if payload.temperature_c is not None and payload.product_type in temp_limits:
        if payload.temperature_c > temp_limits[payload.product_type]:
            temperature_message = (
                f"Temperatura de recebimento fora da faixa para {payload.product_type} "
                f"({payload.temperature_c}°C)"
            )
            if nc is None:
                nc = _open_nc(
                    db,
                    current_user,
                    description=temperature_message,
                    corrective_action=payload.corrective_action,
                )
            else:
                nc.description = f"{nc.description}; {temperature_message}"

    log = ReceivingLog(
        **payload.model_dump(),
        receiver_user_id=current_user.id,
        nonconformity_id=nc.id if nc else None,
    )
    db.add(log)
    db.commit()
    db.refresh(log)
    return ReceivingLogRead.model_validate(log)


@router.get("/receiving", response_model=list[ReceivingLogRead])
def list_receiving_logs(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> list[ReceivingLogRead]:
    logs = db.scalars(select(ReceivingLog).order_by(ReceivingLog.log_date.desc())).all()
    return [ReceivingLogRead.model_validate(log) for log in logs]


@router.post("/cleaning", response_model=CleaningLogRead, status_code=status.HTTP_201_CREATED)
def create_cleaning_log(
    payload: CleaningLogCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> CleaningLogRead:
    nonconformity_id = None
    if payload.status == ConformityStatus.NC:
        nc = _open_nc(
            db,
            current_user,
            description=f"Não conformidade de limpeza em {payload.area} - {payload.item_name}",
            corrective_action=None,
        )
        nonconformity_id = nc.id

    log = CleaningLog(
        **payload.model_dump(),
        responsible_user_id=current_user.id,
        nonconformity_id=nonconformity_id,
    )
    db.add(log)
    db.commit()
    db.refresh(log)
    return CleaningLogRead.model_validate(log)


@router.get("/cleaning", response_model=list[CleaningLogRead])
def list_cleaning_logs(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> list[CleaningLogRead]:
    logs = db.scalars(select(CleaningLog).order_by(CleaningLog.logged_at.desc())).all()
    return [CleaningLogRead.model_validate(log) for log in logs]
