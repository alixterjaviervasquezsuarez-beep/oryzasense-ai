from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field

from app.schemas.common import ORMBase


class RoleResponse(ORMBase):
    id: int
    name: str
    description: Optional[str] = None


class FarmerMiniResponse(ORMBase):
    id: int
    farm_name: str
    region: str
    province: Optional[str] = None
    district: Optional[str] = None


class UserProfileResponse(ORMBase):
    id: int
    email: EmailStr
    full_name: str
    phone: Optional[str] = None
    avatar_url: Optional[str] = None
    is_active: bool
    role: RoleResponse
    farmer_profile: Optional[FarmerMiniResponse] = None
    last_login: Optional[datetime] = None
    created_at: datetime


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=4, max_length=128)


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int
    user: UserProfileResponse


class RefreshRequest(BaseModel):
    refresh_token: str


class RecoverPasswordRequest(BaseModel):
    email: EmailStr


class ResetPasswordRequest(BaseModel):
    email: EmailStr
    recovery_code: str = Field(min_length=4)
    new_password: str = Field(min_length=6, max_length=128)
