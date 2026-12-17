import threading
from http.server import ThreadingHTTPServer

import pytest
from playwright.sync_api import Page, expect

from delivery_app.service import DeliveryService
from delivery_app.web_app import create_handler


@pytest.fixture
def live_server_url():
    service = DeliveryService()
    server = ThreadingHTTPServer(("127.0.0.1", 0), create_handler(service))
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{port}"
    finally:
        server.shutdown()
        server.server_close()


def test_e2e_calculate_order_in_browser(page: Page, live_server_url: str) -> None:
    page.goto(live_server_url)
    page.fill("input[name='order_id']", "WEB-101")
    page.select_option("select[name='tariff']", "STANDARD")
    page.fill("input[name='weight_kg']", "2")
    page.fill("input[name='distance_km']", "10")
    page.click("button[type='submit']")

    expect(page.locator(".order-id")).to_contain_text("WEB-101")
    expect(page.locator(".total")).to_contain_text("300.00")


def test_e2e_invalid_weight_shows_error(page: Page, live_server_url: str) -> None:
    page.goto(live_server_url)
    page.fill("input[name='order_id']", "WEB-ERR")
    page.fill("input[name='weight_kg']", "-5")
    page.fill("input[name='distance_km']", "10")
    page.click("button[type='submit']")

    expect(page.locator(".error")).to_contain_text("Ошибка:")
