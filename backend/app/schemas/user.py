"""CLEARPATH CDP — User schemas."""
import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserBase(BaseModel):
    email: EmailStr
    full_name: str = Field(..., min_length=2)
    role: Literal["ADMIN", "OPERATOR", "VIEWER"] = "OPERATOR"
    company_name: str | None = None
    npwp: str | None = Field(None, max_length=16)


class UserCreate(UserBase):
    password: str = Field(..., min_length=8)


class UserUpdate(BaseModel):
    email: EmailStr | None = None
    full_name: str | None = Field(None, min_length=2)
    role: Literal["ADMIN", "OPERATOR", "VIEWER"] | None = None
    company_name: str | None = None
    npwp: str | None = Field(None, max_length=16)
    is_active: bool | None = None
    password: str | None = Field(None, min_length=8)


class UserResponse(UserBase):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    is_active: bool
    last_login: datetime | None
    created_at: datetime
    updated_at: datetime
