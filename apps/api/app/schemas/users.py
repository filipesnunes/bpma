from pydantic import BaseModel, ConfigDict, EmailStr

from app.models import RoleName


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: EmailStr
    role: RoleName


class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str
    role: RoleName
