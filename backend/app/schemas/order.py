from sqlmodel import SQLModel, Field
from datetime import datetime

class OrderItemCreate(SQLModel):
    product_id: int
    quantity: int = Field(ge=1)

class OrderCreate(SQLModel):
    items: list[OrderItemCreate] = Field(min_length=1)
    has_permit_statement: bool

class OrderItemRead(SQLModel):
    product_id: int
    quantity: int = Field(ge=1)
    unit_price: float = Field(ge=0)

class OrderRead(SQLModel):
    id: int
    reservation_code: str
    total_price: float = Field(ge=0)
    has_permit_statement: bool
    created_at: datetime
    items: list[OrderItemRead] = Field(min_length=1)