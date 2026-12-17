from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs

from .models import OrderInput, OrderStatus, TariffType
from .service import DeliveryService

HTML_TEMPLATE = """<!doctype html>
<html lang="ru">
<head>
  <meta charset="utf-8" />
  <title>Калькулятор доставки v2</title>
</head>
<body>
  <h1>Калькулятор доставки</h1>
  <form method="POST" action="/calculate">
    <label>ID заказа: <input type="text" name="order_id" required /></label><br/>
    <label>Тариф:
      <select name="tariff">
        <option value="STANDARD">STANDARD</option>
        <option value="EXPRESS">EXPRESS</option>
        <option value="CARGO">CARGO</option>
        <option value="ECONOMY">ECONOMY</option>
      </select>
    </label><br/>
    <label>Вес (кг): <input type="number" step="0.1" name="weight_kg" value="2" required /></label><br/>
    <label>Дистанция (км): <input type="number" step="0.1" name="distance_km" value="10" required /></label><br/>
    <label>Промокод: <input type="text" name="promo_code" value="" /></label><br/>
    <button type="submit">Рассчитать</button>
  </form>
  <div id="result">{result_block}</div>
</body>
</html>
"""


def create_handler(service: DeliveryService):
    class DeliveryHandler(BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            body = HTML_TEMPLATE.format(result_block="").encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_POST(self) -> None:
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length).decode("utf-8")
            form = parse_qs(raw)
            try:
                order_input = OrderInput(
                    order_id=form.get("order_id", [""])[0],
                    tariff=TariffType(form.get("tariff", ["STANDARD"])[0]),
                    weight_kg=float(form.get("weight_kg", ["0"])[0]),
                    distance_km=float(form.get("distance_km", ["0"])[0]),
                    promo_code=form.get("promo_code", [""])[0],
                    status=OrderStatus.NEW,
                )
                record = service.calculate_order(order_input)
                result_html = (
                    f"<p class='total'>Итого: {record.total:.2f}</p>"
                    f"<p class='order-id'>Заказ: {record.order_id}</p>"
                )
                status_code = 200
            except (ValueError, KeyError) as exc:
                result_html = f"<p class='error'>Ошибка: {exc}</p>"
                status_code = 400

            body = HTML_TEMPLATE.format(result_block=result_html).encode("utf-8")
            self.send_response(status_code)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, format: str, *args: object) -> None:
            return

    return DeliveryHandler


def run_server(host: str = "127.0.0.1", port: int = 8080) -> None:
    service = DeliveryService()
    server = ThreadingHTTPServer((host, port), create_handler(service))
    print(f"Сервер запущен: http://{host}:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
