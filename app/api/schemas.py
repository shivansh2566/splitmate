from pydantic import BaseModel, Field, EmailStr
from typing import Optional

class UserCreateSchema(BaseModel):
    email: EmailStr
    name: str

class GroupCreateSchema(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    base_currency: str = Field("USD", min_length=3, max_length=3)

class InvitationCreateSchema(BaseModel):
    email: EmailStr

class ExpenseCreateSchema(BaseModel):
    description: str = Field(..., min_length=1, max_length=255)
    amount_cents: int = Field(..., gt=0)
    payer_id: str
