from datetime import datetime
from pydantic import BaseModel, EmailStr, ConfigDict, Field

class RegisterIn(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)

class LoginIn(BaseModel):
    email: EmailStr
    password: str

class UserOut(BaseModel):
    id: int
    name: str
    email: EmailStr
    model_config = ConfigDict(from_attributes=True)

class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut

class DocumentCreate(BaseModel):
    title: str = Field(default="Untitled document", min_length=1, max_length=200)

class DocumentUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    content: str | None = None

class DocumentOut(BaseModel):
    id: int
    title: str
    content: str
    owner_id: int
    owner_name: str
    access: str
    updated_at: datetime

class ShareIn(BaseModel):
    email: EmailStr
    permission: str = Field(default="editor", pattern="^(editor|viewer)$")

class ShareOut(BaseModel):
    id: int
    user: UserOut
    permission: str
