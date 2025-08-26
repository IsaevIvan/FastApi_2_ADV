from pydantic import BaseModel, Field, EmailStr
from typing import Optional, List
from datetime import datetime
from enum import Enum

class UserGroup(str, Enum):
    USER = "user"
    ADMIN = "admin"

# Модели для пользователей
class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    group: UserGroup = Field(default=UserGroup.USER)

class UserCreate(UserBase):
    password: str = Field(..., min_length=6)

class UserUpdate(BaseModel):
    username: Optional[str] = Field(None, min_length=3, max_length=50)
    password: Optional[str] = Field(None, min_length=6)
    group: Optional[UserGroup] = None

class UserResponse(UserBase):
    id: int
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True

# Модели для объявлений
class AdvertisementBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=100)
    description: str = Field(..., min_length=1, max_length=500)
    price: float = Field(..., gt=0)
    author: str = Field(..., min_length=1, max_length=50)

class AdvertisementCreate(AdvertisementBase):
    pass

class AdvertisementUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = Field(None, min_length=1, max_length=500)
    price: Optional[float] = Field(None, gt=0)
    author: Optional[str] = Field(None, min_length=1, max_length=50)

class AdvertisementResponse(AdvertisementBase):
    id: int
    created_at: datetime
    owner_id: int

    class Config:
        from_attributes = True

# Модели для аутентификации
class LoginRequest(BaseModel):
    username: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

class TokenData(BaseModel):
    user_id: int
    username: str
    group: str