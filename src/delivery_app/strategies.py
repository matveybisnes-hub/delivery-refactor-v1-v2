from __future__ import annotations

from abc import ABC, abstractmethod

from delivery_app.models import (
    HALF50_MAX_DISCOUNT,
    HEAVY_WEIGHT_THRESHOLD_KG,
    LONG_DISTANCE_THRESHOLD_KM,
    MIN_DELIVERY_CHARGE,
    SHIPPED_SURCHARGE,
    OrderStatus,
    TariffType,
)


class TariffStrategy(ABC):
    base_fee: float
    per_kg_rate: float
    per_km_rate: float

    @abstractmethod
    def calculate_base(self, weight_kg: float, distance_km: float) -> float:
        """Рассчитывает базовую стоимость доставки по весу и дистанции."""


class StandardTariffStrategy(TariffStrategy):
    base_fee = 150.0
    per_kg_rate = 25.0
    per_km_rate = 12.0

    def calculate_base(self, weight_kg: float, distance_km: float) -> float:
        return (
            self.base_fee
            + weight_kg * self.per_kg_rate
            + distance_km * self.per_km_rate
        )


class ExpressTariffStrategy(TariffStrategy):
    base_fee = 350.0
    per_kg_rate = 40.0
    per_km_rate = 22.0

    def calculate_base(self, weight_kg: float, distance_km: float) -> float:
        return (
            self.base_fee
            + weight_kg * self.per_kg_rate
            + distance_km * self.per_km_rate
        ) * 1.25


class CargoTariffStrategy(TariffStrategy):
    base_fee = 800.0
    per_kg_rate = 60.0
    per_km_rate = 35.0
    multiplier = 1.3

    def calculate_base(self, weight_kg: float, distance_km: float) -> float:
        subtotal = (
            self.base_fee
            + weight_kg * self.per_kg_rate
            + distance_km * self.per_km_rate
        )
        if weight_kg > HEAVY_WEIGHT_THRESHOLD_KG:
            subtotal += (weight_kg - HEAVY_WEIGHT_THRESHOLD_KG) * 45.0
        return subtotal * self.multiplier


class EconomyTariffStrategy(TariffStrategy):
    base_fee = 90.0
    per_kg_rate = 15.0
    per_km_rate = 8.0
    long_distance_discount = 0.9

    def calculate_base(self, weight_kg: float, distance_km: float) -> float:
        subtotal = (
            self.base_fee
            + weight_kg * self.per_kg_rate
            + distance_km * self.per_km_rate
        )
        if distance_km > LONG_DISTANCE_THRESHOLD_KM:
            subtotal *= self.long_distance_discount
        return subtotal


TARIFF_STRATEGIES: dict[TariffType, TariffStrategy] = {
    TariffType.STANDARD: StandardTariffStrategy(),
    TariffType.EXPRESS: ExpressTariffStrategy(),
    TariffType.CARGO: CargoTariffStrategy(),
    TariffType.ECONOMY: EconomyTariffStrategy(),
}


def calculate_discount(amount: float, promo_code: str) -> float:
    code = promo_code.strip().upper()
    if not code:
        return 0.0
    if code == "SAVE10":
        return min(amount * 0.10, 500.0)
    if code == "HALF50":
        return min(amount * 0.50, HALF50_MAX_DISCOUNT)
    if code == "NEWUSER":
        return 200.0
    if code == "VIP20":
        return amount * 0.20
    raise ValueError(f"Unknown promo code: {promo_code}")


def apply_status_adjustment(amount: float, status: OrderStatus) -> tuple[str, float]:
    if status == OrderStatus.CANCELLED:
        return "Отменён", 0.0
    adjusted = max(amount, MIN_DELIVERY_CHARGE)
    if status == OrderStatus.SHIPPED:
        return "Отправлен", adjusted + SHIPPED_SURCHARGE
    if status == OrderStatus.DELIVERED:
        return "Доставлен", adjusted
    if status == OrderStatus.PAID:
        return "Оплачен", adjusted
    return "Создан", adjusted
