from pathlib import Path

from .models import OrderInput, OrderStatus, TariffType
from .repository import JsonOrderRepository
from .service import DeliveryService


def run_cli(storage_file: Path = Path("orders_v2.json")) -> None:
    service = DeliveryService(JsonOrderRepository(storage_file))
    print("=== Калькулятор доставки v2 ===")
    while True:
        order_id = input("ID заказа (или exit): ").strip()
        if order_id.lower() == "exit":
            break
        raw_tariff = (
            input("Тариф (STANDARD/EXPRESS/CARGO/ECONOMY): ").strip().upper()
            or "STANDARD"
        )
        try:
            weight_kg = float(input("Вес кг: ").strip() or "1")
            distance_km = float(input("Дистанция км: ").strip() or "5")
            promo_code = input("Промокод (или пусто): ").strip()
            raw_status = (
                input("Статус (NEW/PAID/SHIPPED/DELIVERED/CANCELLED): ")
                .strip()
                .upper()
                or "NEW"
            )
            order_input = OrderInput(
                order_id=order_id,
                tariff=TariffType(raw_tariff),
                weight_kg=weight_kg,
                distance_km=distance_km,
                promo_code=promo_code,
                status=OrderStatus(raw_status),
            )
            record = service.calculate_order(order_input)
            print(
                f"Заказ {record.order_id} ({record.tariff}): "
                f"статус={record.status} [{record.status_note}], итого={record.total:.2f}"
            )
        except ValueError as exc:
            print(f"Ошибка ввода: {exc}")


if __name__ == "__main__":
    run_cli()
