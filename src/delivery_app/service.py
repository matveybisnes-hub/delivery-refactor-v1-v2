from __future__ import annotations

from .models import OrderInput, OrderRecord
from .repository import JsonOrderRepository
from .strategies import (
    TARIFF_STRATEGIES,
    apply_status_adjustment,
    calculate_discount,
)


class DeliveryService:
    def __init__(self, repository: JsonOrderRepository | None = None) -> None:
        self._repository = repository
        self._orders: list[OrderRecord] = (
            repository.load_all() if repository is not None else []
        )

    @property
    def orders(self) -> list[OrderRecord]:
        return list(self._orders)

    def calculate_order(self, order_input: OrderInput) -> OrderRecord:
        strategy = TARIFF_STRATEGIES[order_input.tariff]
        base_cost = strategy.calculate_base(
            order_input.weight_kg,
            order_input.distance_km,
        )
        discount = calculate_discount(base_cost, order_input.promo_code)
        status_note, final_total = apply_status_adjustment(
            base_cost - discount,
            order_input.status,
        )
        tags: list[str] = [order_input.tariff.value]
        if order_input.promo_code.strip():
            tags.append(f"promo:{order_input.promo_code.strip().upper()}")

        record = OrderRecord(
            order_id=order_input.order_id.strip(),
            tariff=order_input.tariff,
            weight_kg=order_input.weight_kg,
            distance_km=order_input.distance_km,
            promo_code=order_input.promo_code.strip().upper(),
            status=order_input.status,
            status_note=status_note,
            total=final_total,
            tags=tags,
        )
        self._orders.append(record)
        if self._repository is not None:
            self._repository.save_all(self._orders)
        return record
