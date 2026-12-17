from abc import ABC

from .models import (
    HALF50_MAX_DISCOUNT,
    HEAVY_WEIGHT_THRESHOLD_KG,
    LONG_DISTANCE_THRESHOLD_KM,
    MIN_DELIVERY_CHARGE,
    SHIPPED_SURCHARGE,
    OrderStatus,
    TariffType,
)


class TariffStrategy(ABC):
    base_rate: float
    weight_rate: float
    distance_rate: float
    heavy_surcharge_rate: float
    long_distance_multiplier: float

    def calculate_base(self, weight_kg: float, distance_km: float) -> float:
        cost = (
            self.base_rate
            + weight_kg * self.weight_rate
            + distance_km * self.distance_rate
        )
        if weight_kg > HEAVY_WEIGHT_THRESHOLD_KG:
            cost += (weight_kg - HEAVY_WEIGHT_THRESHOLD_KG) * self.heavy_surcharge_rate
        if distance_km > LONG_DISTANCE_THRESHOLD_KM:
            cost *= self.long_distance_multiplier
        return cost


class StandardTariffStrategy(TariffStrategy):
    base_rate = 150.0
    weight_rate = 25.0
    distance_rate = 10.0
    heavy_surcharge_rate = 15.0
    long_distance_multiplier = 1.15


class ExpressTariffStrategy(TariffStrategy):
    base_rate = 350.0
    weight_rate = 45.0
    distance_rate = 22.0
    heavy_surcharge_rate = 30.0
    long_distance_multiplier = 1.25


class CargoTariffStrategy(TariffStrategy):
    base_rate = 800.0
    weight_rate = 60.0
    distance_rate = 35.0
    heavy_surcharge_rate = 45.0
    long_distance_multiplier = 1.30


class EconomyTariffStrategy(TariffStrategy):
    base_rate = 90.0
    weight_rate = 15.0
    distance_rate = 6.0
    heavy_surcharge_rate = 10.0
    long_distance_multiplier = 1.05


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
        return amount * 0.10
    if code == "VIP20":
        return amount * 0.20
    if code == "HALF50":
        return min(amount * 0.50, HALF50_MAX_DISCOUNT)
    raise ValueError(f"Unknown promo code: {promo_code}")


STATUS_NOTES: dict[OrderStatus, str] = {
    OrderStatus.NEW: "Создан",
    OrderStatus.PAID: "Оплачен",
    OrderStatus.SHIPPED: "В пути",
    OrderStatus.DELIVERED: "Доставлен",
    OrderStatus.CANCELLED: "Отменён",
}


def apply_status_adjustment(total: float, status: OrderStatus) -> tuple[str, float]:
    note = STATUS_NOTES[status]
    if status == OrderStatus.CANCELLED:
        return note, 0.0
    adjusted = max(total, MIN_DELIVERY_CHARGE)
    if status == OrderStatus.SHIPPED:
        adjusted += SHIPPED_SURCHARGE
    return note, round(adjusted, 2)
