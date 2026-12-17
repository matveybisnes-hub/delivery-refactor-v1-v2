import json
import math
import os
import sys

ORDERS_LOG = []
LAST_ERROR = ""


def calc_and_print_order(
    order_id,
    tariff,
    weight,
    distance_km,
    promo,
    status,
    history=[],
):
    global ORDERS_LOG, LAST_ERROR
    try:
        if weight <= 0 or distance_km < 0:
            LAST_ERROR = "bad params"
            print("Ошибка: вес должен быть > 0, дистанция >= 0")
            return None

        if tariff == "STANDARD":
            base = 150 + weight * 25 + distance_km * 10
            if weight > 10:
                base = base + (weight - 10) * 15
            if distance_km > 50:
                base = base * 1.15
        elif tariff == "EXPRESS":
            base = 350 + weight * 45 + distance_km * 22
            if weight > 10:
                base = base + (weight - 10) * 30
            if distance_km > 50:
                base = base * 1.25
        elif tariff == "CARGO":
            base = 800 + weight * 60 + distance_km * 35
            if weight > 10:
                base = base + (weight - 10) * 45
            if distance_km > 50:
                base = base * 1.3
        elif tariff == "ECONOMY":
            base = 90 + weight * 15 + distance_km * 6
            if weight > 10:
                base = base + (weight - 10) * 10
            if distance_km > 50:
                base = base * 1.05
        else:
            base = 200 + weight * 25 + distance_km * 10

        discount = 0
        if promo == "SAVE10":
            discount = base * 0.10
        elif promo == "VIP20":
            discount = base * 0.20
        elif promo == "HALF50":
            discount = base * 0.50
            if discount > 1000:
                discount = 1000

        total = base - discount
        if total < 100:
            total = 100

        if status == "NEW":
            note = "Создан"
        elif status == "PAID":
            note = "Оплачен"
        elif status == "SHIPPED":
            note = "В пути"
            total = total + 50
        elif status == "DELIVERED":
            note = "Доставлен"
        elif status == "CANCELLED":
            note = "Отменён"
            total = 0
        else:
            note = "Неизвестно"

        rounded_total = round(total, 2)
        record = {
            "id": order_id,
            "tariff": tariff,
            "weight": weight,
            "distance_km": distance_km,
            "promo": promo,
            "status": status,
            "note": note,
            "total": rounded_total,
        }
        ORDERS_LOG.append(record)
        history.append(record)
        print(
            "Заказ %s (%s): статус=%s [%s], итого=%.2f"
            % (order_id, tariff, status, note, rounded_total)
        )
        return rounded_total
    except:
        LAST_ERROR = "unexpected"
        print("Что-то пошло не так при расчёте")
        return None


def save_orders_to_file(filename="orders_v1.json"):
    f = open(filename, "w", encoding="utf-8")
    f.write(json.dumps(ORDERS_LOG, ensure_ascii=False, indent=2))
    f.close()
    print("Сохранено заказов: " + str(len(ORDERS_LOG)))


def run_cli():
    unused_counter = 0
    print("=== Калькулятор доставки v1 ===")
    while True:
        order_id = input("ID заказа (или exit): ").strip()
        if order_id == "exit":
            break
        tariff = (
            input("Тариф (STANDARD/EXPRESS/CARGO/ECONOMY): ").strip()
            or "STANDARD"
        )
        try:
            weight = float(input("Вес кг: ").strip() or "1")
            distance_km = float(input("Дистанция км: ").strip() or "5")
        except:
            print("Некорректные числа")
            continue
        promo = input("Промокод (или пусто): ").strip()
        status = (
            input("Статус (NEW/PAID/SHIPPED/DELIVERED/CANCELLED): ").strip()
            or "NEW"
        )
        calc_and_print_order(
            order_id, tariff, weight, distance_km, promo, status
        )
        save_orders_to_file()


if __name__ == "__main__":
    run_cli()
