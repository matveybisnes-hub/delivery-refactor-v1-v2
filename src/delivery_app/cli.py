from __future__ import annotations

from delivery_app.models import OrderInput, OrderStatus, TariffType
from delivery_app.service import DeliveryService


def run_cli(service: DeliveryService | None = None) -> None:
    target_service = service or DeliveryService()
    print("Калькулятор доставки v2 (введите 'exit' для выхода)")

    while True:
        order_id = input("ID заказа: ").strip()
        if order_id.lower() == "exit":
            break

        tariff_raw = input("Тариф (STANDARD/EXPRESS/CARGO/ECONOMY): ").strip().upper()
        weight_raw = input("Вес (кг): ").strip()
        distance_raw = input("Дистанция (км): ").strip()
        promo_raw = input("Промокод (или Enter): ").strip() or None
        status_raw = (
            input("Статус (NEW/IN_TRANSIT/DELIVERED/CANCELLED): ").strip().upper()
        )

        try:
            order_input = OrderInput(
                order_id=order_id,
                tariff=TariffType(tariff_raw),
                weight_kg=float(weight_raw),
                distance_km=float(distance_raw),
                promo_code=promo_raw,
                status=OrderStatus(status_raw or "NEW"),
            )
            record = target_service.calculate_order(order_input)
            print(
                f"Заказ {record.order_id} ({record.tariff}): "
                f"статус={record.status} [{record.status_note}], "
                f"итого={record.total:.2f}"
            )
        except ValueError as exc:
            print(f"Ошибка ввода или расчёта: {exc}")


if __name__ == "__main__":
    run_cli()
