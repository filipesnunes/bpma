from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.models import Role, RoleName, User
from app.services.template_seed import seed_default_templates


DEFAULT_ROLES: list[tuple[RoleName, str]] = [
    (RoleName.operator, "Operador"),
    (RoleName.supervisor, "Supervisor"),
    (RoleName.quality, "Qualidade"),
    (RoleName.admin, "Administrador"),
]


def ensure_roles_and_admin(db: Session) -> None:
    for role_name, description in DEFAULT_ROLES:
        role = db.scalar(select(Role).where(Role.name == role_name))
        if role is None:
            db.add(Role(name=role_name, description=description))

    db.flush()

    admin_role = db.scalar(select(Role).where(Role.name == RoleName.admin))
    if admin_role is None:
        return

    admin_user = db.scalar(select(User).where(User.email == "admin@bpma.app"))
    if admin_user is None:
        db.add(
            User(
                name="Administrador",
                email="admin@bpma.app",
                password_hash=hash_password("admin123"),
                role_id=admin_role.id,
            )
        )


def bootstrap_defaults(db: Session) -> None:
    ensure_roles_and_admin(db)
    seed_default_templates(db)
