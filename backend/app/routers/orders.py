from fastapi import APIRouter, status, Depends
from sqlmodel import Session
from schemas import OrderRead, OrderCreate
from models import Order
from database import get_session
from services.order_service import create_order

router = APIRouter(prefix="/api/orders", tags=["orders"])

@router.post("", response_model=OrderRead, status_code=status.HTTP_201_CREATED)
def place_order(order_data: OrderCreate, session: Session = Depends(get_session)) -> Order:
    return create_order(order_data=order_data, session=session)