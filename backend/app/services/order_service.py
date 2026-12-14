from sqlmodel import Session, select, col
from app.schemas import OrderCreate, OrderItemCreate
from app.models import Product, ReservationCode, Order, OrderItem
from app.exceptions import ResourceNotFoundError, InsufficientStockError, PermitRequiredError
from collections.abc import Sequence
from datetime import datetime, timezone

def create_order(order_data: OrderCreate, session: Session) -> Order:
    order_items: list[OrderItemCreate] = _aggregate_item_quantities(order_data.items)
    products_by_id: dict[int, Product] = _fetch_products(order_items=order_items, session=session)
    _validate_stock(order_items=order_items, products=products_by_id)
    _validate_permit_requirement(products=products_by_id, has_permit_statement=order_data.has_permit_statement)
    reservation_code: str = _generate_reservation_code(session=session)

    total_price: float = 0.0
    new_order_items: list[OrderItem] = []
    for item in order_items:
        db_product = products_by_id[item.product_id]
        db_product.in_stock -= item.quantity
        total_price += db_product.price * item.quantity
        new_order_items.append(OrderItem(
            product_id=item.product_id,
            quantity=item.quantity,
            unit_price=db_product.price
        ))
    placed_order = Order(
        reservation_code=reservation_code, 
        total_price=round(total_price, 2), 
        has_permit_statement=order_data.has_permit_statement, 
        items=new_order_items
    )
    session.add(placed_order)
    session.commit()
    session.refresh(placed_order)
    return placed_order

def _aggregate_item_quantities(items: list[OrderItemCreate]) -> list[OrderItemCreate]:
    aggregated: list[OrderItemCreate] = []
    for item in items:
        found_existing = next(filter(lambda aggregated_item: aggregated_item.product_id == item.product_id, aggregated), None)
        if found_existing:
            found_existing.quantity += item.quantity
        else:
            aggregated.append(item.model_copy())
    return aggregated

def _fetch_products(order_items: list[OrderItemCreate], session: Session) -> dict[int, Product]:
    product_ids: list[int] = [p.product_id for p in order_items]
    query = select(Product).where(col(Product.id).in_(product_ids))
    raw_result: Sequence[Product] = session.exec(query).all()
    products_by_id: dict[int, Product] = {product.id: product for product in raw_result if product.id is not None}
    for item in order_items:
        if item.product_id not in products_by_id:
            raise ResourceNotFoundError("Product", item.product_id)
    return products_by_id

def _validate_stock(order_items: list[OrderItemCreate], products: dict[int, Product]) -> None:
    for item in order_items:
        current_product = products[item.product_id]
        if item.quantity > current_product.in_stock:
            raise InsufficientStockError(current_product.name, item.quantity, current_product.in_stock)

        
def _validate_permit_requirement(products: dict[int, Product], has_permit_statement: bool) -> None:
    for _, product in products.items():
        if product.requires_permit and not has_permit_statement:
            raise PermitRequiredError()

def _generate_reservation_code(session: Session) -> str:
    current_year: int = datetime.now(timezone.utc).year
    select_query = select(ReservationCode).where(col(ReservationCode.year) == current_year)
    result: ReservationCode | None = session.exec(select_query).first()
    if result is None:
        new_entry = ReservationCode(year=current_year, last_number=1)
        session.add(new_entry)
        result = new_entry
    last_code_number: int = result.last_number
    result.last_number += 1
    return f"REZ/{current_year}/{last_code_number:04d}"