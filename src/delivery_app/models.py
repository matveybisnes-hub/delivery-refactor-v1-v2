from dataclasses import dataclass, field
from enum import StrEnum


class TariffType(StrEnum):
    STANDARD = "STANDARD"
    EXPRESS = "EXPRESS"
    CARGO = "CARGO"
    ECONOMY = "ECONOMY"


class OrderStatus(StrEnum):
    NEW = "NEW"
    PAID = "PAID"
    SHIPPED = "SHIPPED"
    DELIVERED = "DELIVERED"
    CANCELLED = "CANCELLED"


MIN_DELIVERY_CHARGE = 100.0
HEAVY_WEIGHT_THRESHOLD_KG = 10.0
LONG_DISTANCE_THRESHOLD_KM = 50.0
SHIPPED_SURCHARGE = 50.0
HALF50_MAX_DISCOUNT = 1000.0


@dataclass(frozen=True)
class OrderInput:
    order_id: str
    tariff: TariffType
    weight_kg: float
    distance_km: float
    promo_code: str = ""
    status: OrderStatus = OrderStatus.NEW

    def __post_init__(self) -> None:
        if not self.order_id.strip():
            raise ValueError("order_id must not be empty")
        if self.weight_kg <= 0:
            raise ValueError("weight_kg must be greater than 0")
        if self.distance_km < 0:
            raise ValueError("distance_km must not be negative")


@dataclass
class OrderRecord:
    order_id: str
    tariff: TariffType
    weight_kg: float
    distance_km: float
    promo_code: str
    status: OrderStatus
    status_note: str
    total: float
    tags: list[str] = field(default_factory=list)
