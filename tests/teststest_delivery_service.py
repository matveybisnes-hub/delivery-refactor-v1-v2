from pathlib import Path

import pytest

from delivery_app.models import OrderInput, OrderStatus, TariffType
from delivery_app.repository import JsonOrderRepository
from delivery_app.service import DeliveryService


def test_standard_tariff_positive() -> None:
    service = DeliveryService()
    record = service.calculate_order(
        OrderInput(
            order_id="ORD-1",
            tariff=TariffType.STANDARD,
            weight_kg=2.0,
            distance_km=10.0,
        )
    )
    assert record.total == 300.0
    assert record.status_note == "Создан"


def test_express_heavy_and_long_distance() -> None:
    service = DeliveryService()
    record = service.calculate_order(
        OrderInput(
            order_id="ORD-2",
            tariff=TariffType.EXPRESS,
            weight_kg=12.0,
            distance_km=60.0,
        )
    )
    assert record.total == 2837.5


def test_promo_save10_and_vip20() -> None:
    service = DeliveryService()
    r1 = service.calculate_order(
        OrderInput("ORD-3", TariffType.STANDARD, 4.0, 10.0, promo_code="save10")
    )
    assert r1.total == 315.0

    r2 = service.calculate_order(
        OrderInput("ORD-4", TariffType.STANDARD, 4.0, 10.0, promo_code="VIP20")
    )
    assert r2.total == 280.0


def test_promo_half50_cap_at_1000() -> None:
    service = DeliveryService()
    record = service.calculate_order(
        OrderInput(
            order_id="ORD-5",
            tariff=TariffType.CARGO,
            weight_kg=50.0,
            distance_km=100.0,
            promo_code="HALF50",
        )
    )
    assert record.total == 8490.0


def test_min_delivery_charge_boundary() -> None:
    service = DeliveryService()
    record = service.calculate_order(
        OrderInput(
            order_id="ORD-6",
            tariff=TariffType.ECONOMY,
            weight_kg=0.1,
            distance_km=0.0,
        )
    )
    assert record.total == 100.0


def test_zero_distance_boundary() -> None:
    service = DeliveryService()
    record = service.calculate_order(
        OrderInput(
            order_id="ORD-7",
            tariff=TariffType.STANDARD,
            weight_kg=1.0,
            distance_km=0.0,
        )
    )
    assert record.total == 175.0


def test_shipped_surcharge_and_cancelled_zero() -> None:
    service = DeliveryService()
    shipped = service.calculate_order(
        OrderInput(
            "ORD-8", TariffType.STANDARD, 2.0, 10.0, status=OrderStatus.SHIPPED
        )
    )
    assert shipped.total == 350.0
    assert shipped.status_note == "В пути"

    cancelled = service.calculate_order(
        OrderInput(
            "ORD-9", TariffType.CARGO, 10.0, 20.0, status=OrderStatus.CANCELLED
        )
    )
    assert cancelled.total == 0.0
    assert cancelled.status_note == "Отменён"


def test_repository_persistence(tmp_path: Path) -> None:
    storage_file = tmp_path / "orders.json"
    repo = JsonOrderRepository(storage_file)
    service = DeliveryService(repo)
    service.calculate_order(OrderInput("ORD-10", TariffType.STANDARD, 2.0, 5.0))

    reloaded = DeliveryService(JsonOrderRepository(storage_file))
    assert len(reloaded.orders) == 1
    assert reloaded.orders[0].order_id == "ORD-10"


def test_invalid_weight_and_distance_raise_value_error() -> None:
    with pytest.raises(ValueError):
        OrderInput("ORD-BAD-1", TariffType.STANDARD, 0.0, 5.0)
    with pytest.raises(ValueError):
        OrderInput("ORD-BAD-2", TariffType.STANDARD, 2.0, -1.0)


def test_unknown_promo_raises_value_error() -> None:
    service = DeliveryService()
    with pytest.raises(ValueError):
        service.calculate_order(
            OrderInput(
                "ORD-BAD-3", TariffType.STANDARD, 2.0, 5.0, promo_code="FAKE99"
            )
        )
