from datetime import datetime

from pydantic import BaseModel, ConfigDict


class UserInvite(BaseModel):
    full_name: str
    email: str
    role: str = "member"
    password: str = "ChangeMe123!"


class UserRoleUpdate(BaseModel):
    role: str


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    full_name: str
    email: str
    role: str
    is_active: bool
    tenant_id: int
    created_at: datetime
