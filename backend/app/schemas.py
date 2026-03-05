from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class OrderCreate(BaseModel):
    cliente: str
    peca: str


class OrderRead(BaseModel):
    id: UUID
    cliente: str
    peca: str
    status: str
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True


class OrderStatusUpdate(BaseModel):
    status: str

