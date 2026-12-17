from __future__ import annotations

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs

from delivery_app.models import OrderInput, OrderStatus, TariffType
from delivery_app.service import DeliveryService

HTML_TEMPLATE = """<!doctype html>
<html lang="ru">
<head>
  <meta charset="utf-8" />
  <title>Калькулятор доставки v2</title>
</head>
<body>
  <h1>Калькулятор доставки (v2)</h1>
  <form method="post" action="/calculate">
    <label>ID заказа:
      <input type="text" name="order_id" value="ORD-100" required />
    </label><br/>
    <label>Тариф:
      <select name="tariff">
        <option value="STANDARD">STANDARD</option>
        <option value="EXPRESS">EXPRESS</option>
        <option value="CARGO">CARGO</option>
        <option value="ECONOMY">ECONOMY</option>
      </select>
    </label><br/>
    <label>Вес (кг):
      <input type="number" step="0.1" name="weight_kg" value="2" required />
    </label><br/>
    <label>Дистанция (км):
      <input type="number" step="0.1" name="distance_km" value="10" required />
    </label><br/>
    <label>Промокод: <input type="text" name="promo_code" value="" /></label><br/>
    <button type="submit">Рассчитать</button>
  </form>
  {result_block}
</body>
</html>
"""


def create_handler(service: DeliveryService) -> type[BaseHTTPRequestHandler]:
    class DeliveryHandler(BaseHTTPRequestHandler):
        def _send_html(self, html: str, status_code: int = 200) -> None:
            encoded = html.encode("utf-8")
            self.send_response(status_code)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(encoded)))
            self.end_headers()
            self.wfile.write(encoded)

        def do_GET(self) -> None:
            page = HTML_TEMPLATE.format(result_block="")
            self._send_html(page, status_code=200)

        def do_POST(self) -> None:
            length = int(self.headers.get("Content-Length", "0"))
            raw_body = self.rfile.read(length).decode("utf-8")
            form = parse_qs(raw_body)

            order_id = form.get("order_id", [""])[0].strip()
            tariff_raw = form.get("tariff", ["STANDARD"])[0].strip().upper()
            weight_raw = form.get("weight_kg", ["0"])[0].strip()
            distance_raw = form.get("distance_km", ["0"])[0].strip()
            promo_raw = form.get("promo_code", [""])[0].strip()

            try:
                order_input = OrderInput(
                    order_id=order_id,
                    tariff=TariffType(tariff_raw),
                    weight_kg=float(weight_raw),
                    distance_km=float(distance_raw),
                    promo_code=promo_raw,
                    status=OrderStatus.NEW,
                )
                record = service.calculate_order(order_input)
                result_block = (
                    f"<div id='result'>Итого: {record.total:.2f} | "
                    f"Статус: {record.status} ({record.status_note})</div>"
                )
                self._send_html(
                    HTML_TEMPLATE.format(result_block=result_block), status_code=200
                )
            except ValueError as exc:
                error_block = f"<div id='error'>Ошибка: {exc}</div>"
                self._send_html(
                    HTML_TEMPLATE.format(result_block=error_block), status_code=400
                )

        def log_message(self, format: str, *args: object) -> None:
            return

    return DeliveryHandler


def run_server(
    host: str = "127.0.0.1", port: int = 0, service: DeliveryService | None = None
) -> ThreadingHTTPServer:
    target_service = service or DeliveryService()
    handler_cls = create_handler(target_service)
    return ThreadingHTTPServer((host, port), handler_cls)
