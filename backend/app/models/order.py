from typing import Optional
from sqlmodel import SQLModel, Field, Relationship
from datetime import datetime, timezone

class Order(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    reservation_code: str = Field(unique=True, index=True)
    total_price: float
    has_permit_statement: bool
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    items: list["OrderItem"] = Relationship(
        back_populates="order",
        sa_relationship_kwargs={"cascade": "all, delete-orphan"}
    )


class OrderItem(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    order_id: int | None = Field(default=None, foreign_key="order.id", nullable=False)
    product_id: int = Field(foreign_key="product.id", nullable=False)
    quantity: int
    unit_price: float

    order: Optional["Order"] = Relationship(back_populates="items")

class ReservationCode(SQLModel, table=True):
    year: int = Field(default_factory=lambda: datetime.now(timezone.utc).year, primary_key=True)
    last_number: int = Field(default=1, gt=0)