from fastapi import APIRouter, status, Depends
from sqlmodel import Session
from app.schemas import OrderRead, OrderCreate
from app.models import Order
from app.database import get_session
from app.services.order_service import create_order

router = APIRouter(prefix="/api/orders", tags=["orders"])

@router.post("", response_model=OrderRead, status_code=status.HTTP_201_CREATED)
def place_order(order_data: OrderCreate, session: Session = Depends(get_session)) -> Order:
    return create_order(order_data=order_data, session=session)