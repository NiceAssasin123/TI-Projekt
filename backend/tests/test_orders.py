from datetime import datetime, timezone
from typing import Any
from fastapi.testclient import TestClient
from httpx import Response
from pytest import fixture
from sqlmodel import Session, select
from app.models import Category, Order, Product, ReservationCode
from app.schemas import OrderRead


@fixture(name="sample_products")
def sample_products_fixture(session: Session) -> dict[str, Product]:
    standard_item: Product = Product(
        name="Strzeleckie ochronniki słuchu Earmor",
        manufacturer="Earmor",
        category=Category.ACCESSORIES,
        weight_g=350,
        description="Aktywne ochronniki słuchu tłumiące impulsy akustyczne powyżej 82 dB przy jednoczesnym wzmacnianiu dźwięków otoczenia.",
        price=185.00,
        in_stock=5,
    )
    permit_item: Product = Product(
        name="MPS ARMY",
        manufacturer="FB Radom",
        category=Category.HANDGUN,
        weight_g=780,
        description="Modułowy pistolet samopowtarzalny kalibru 9x19mm Parabellum zaprojektowany przez Fabrykę Broni Łucznik-Radom z polimerowym szkieletem.",
        price=2990.00,
        in_stock=2,
        requires_permit=True,
        caliber="9x19mm",
        barrel_length_mm=104,
        mag_capacity="15+1",
        rail_system="Picatinny",
    )
    session.add(standard_item)
    session.add(permit_item)
    session.commit()
    session.refresh(standard_item)
    session.refresh(permit_item)
    return {"standard": standard_item, "permit": permit_item}


def test_create_order_success_decrements_stock(
    session: Session,
    client: TestClient,
    sample_products: dict[str, Product],
) -> None:
    product: Product = sample_products["standard"]
    current_year: int = datetime.now(timezone.utc).year

    response: Response = client.post(
        "/api/orders",
        json={
            "has_permit_statement": False,
            "items": [{"product_id": product.id, "quantity": 2}],
        },
    )

    assert response.status_code == 201
    order: OrderRead = OrderRead.model_validate_json(response.content)
    assert order.reservation_code == f"REZ/{current_year}/0001"
    assert order.total_price == 370.0
    assert order.has_permit_statement is False
    assert len(order.items) == 1
    assert order.items[0].product_id == product.id
    assert order.items[0].quantity == 2
    assert order.items[0].unit_price == 185.0

    session.refresh(product)
    assert product.in_stock == 3


def test_create_order_increments_reservation_code(
    client: TestClient,
    sample_products: dict[str, Product],
) -> None:
    product: Product = sample_products["standard"]
    current_year: int = datetime.now(timezone.utc).year
    payload: dict[str, Any] = {
        "has_permit_statement": False,
        "items": [{"product_id": product.id, "quantity": 1}],
    }

    first_response: Response = client.post("/api/orders", json=payload)
    second_response: Response = client.post("/api/orders", json=payload)

    assert first_response.status_code == 201
    assert second_response.status_code == 201
    first_order: OrderRead = OrderRead.model_validate_json(first_response.content)
    second_order: OrderRead = OrderRead.model_validate_json(second_response.content)
    assert first_order.reservation_code == f"REZ/{current_year}/0001"
    assert second_order.reservation_code == f"REZ/{current_year}/0002"


def test_create_order_aggregates_duplicate_items(
    session: Session,
    client: TestClient,
    sample_products: dict[str, Product],
) -> None:
    product: Product = sample_products["standard"]

    ok_response: Response = client.post(
        "/api/orders",
        json={
            "has_permit_statement": False,
            "items": [
                {"product_id": product.id, "quantity": 2},
                {"product_id": product.id, "quantity": 2},
            ],
        },
    )

    assert ok_response.status_code == 201
    order: OrderRead = OrderRead.model_validate_json(ok_response.content)
    assert len(order.items) == 1
    assert order.items[0].quantity == 4
    assert order.total_price == 740.0

    session.refresh(product)
    assert product.in_stock == 1

    fail_response: Response = client.post(
        "/api/orders",
        json={
            "has_permit_statement": False,
            "items": [
                {"product_id": product.id, "quantity": 1},
                {"product_id": product.id, "quantity": 1},
            ],
        },
    )
    assert fail_response.status_code == 400
    assert isinstance(fail_response.json()["detail"], str)
    assert fail_response.json()["detail"]


def test_create_order_permit_requirement(
    session: Session,
    client: TestClient,
    sample_products: dict[str, Product],
) -> None:
    permit_product: Product = sample_products["permit"]

    rejected: Response = client.post(
        "/api/orders",
        json={
            "has_permit_statement": False,
            "items": [{"product_id": permit_product.id, "quantity": 1}],
        },
    )
    assert rejected.status_code == 400
    assert isinstance(rejected.json()["detail"], str)
    assert rejected.json()["detail"]
    session.refresh(permit_product)
    assert permit_product.in_stock == 2

    accepted: Response = client.post(
        "/api/orders",
        json={
            "has_permit_statement": True,
            "items": [{"product_id": permit_product.id, "quantity": 1}],
        },
    )
    assert accepted.status_code == 201
    session.refresh(permit_product)
    assert permit_product.in_stock == 1


def test_create_order_insufficient_stock_rolls_back_all_changes(
    session: Session,
    client: TestClient,
    sample_products: dict[str, Product],
) -> None:
    standard_product: Product = sample_products["standard"]
    permit_product: Product = sample_products["permit"]

    response: Response = client.post(
        "/api/orders",
        json={
            "has_permit_statement": True,
            "items": [
                {"product_id": standard_product.id, "quantity": 1},
                {"product_id": permit_product.id, "quantity": 99},
            ],
        },
    )

    assert response.status_code == 400
    assert isinstance(response.json()["detail"], str)
    assert response.json()["detail"]
    session.refresh(standard_product)
    session.refresh(permit_product)
    assert standard_product.in_stock == 5
    assert permit_product.in_stock == 2
    assert session.exec(select(Order)).all() == []
    assert session.exec(select(ReservationCode)).all() == []


def test_create_order_product_not_found(client: TestClient) -> None:
    response: Response = client.post(
        "/api/orders",
        json={
            "has_permit_statement": False,
            "items": [{"product_id": 99999, "quantity": 1}],
        },
    )
    assert response.status_code == 404


def test_create_order_invalid_payload_returns_422(client: TestClient) -> None:
    empty_items: Response = client.post(
        "/api/orders",
        json={"has_permit_statement": False, "items": []},
    )
    zero_quantity: Response = client.post(
        "/api/orders",
        json={
            "has_permit_statement": False,
            "items": [{"product_id": 1, "quantity": 0}],
        },
    )
    assert empty_items.status_code == 422
    assert zero_quantity.status_code == 422