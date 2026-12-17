# Рефакторинг легаси-сервиса: Калькулятор доставки (v1 → v2)

## Описание задачи
Прикладной сервис расчёта стоимости доставки по тарифам (`STANDARD`, `EXPRESS`, `CARGO`, `ECONOMY`), весу, дистанции, промокодам и статусам заказа.

## Эволюция версий
- **v1 (`main`, первый коммит):** монолитный файл `delivery_service.py` с намеренными проблемами легаси-кода (God-функция, сложные `if/elif`, магические числа и строки, дублирование расчётов, изменяемый аргумент по умолчанию `history=[]`, голый `except:`, отсутствие аннотаций типов, жёсткая привязка к `input()`/`print()` и глобальным переменным).
- **v2 (`main` после PR):** декомпозиция на модули (`models.py`, `strategies.py`, `repository.py`, `service.py`, `web_app.py`, `cli.py`), паттерн **Strategy** для тарифов, строгая типизация, тесты на `pytest` и `Playwright`, настроенный `Ruff` и `pre-commit` hook.

## Метрики: Было (v1) / Стало (v2)

| Метрика | Было (v1) | Стало (v2) |
| --- | --- | --- |
| Замечания Ruff (`ruff check delivery_service.py`) | 10 (`F401` ×3, `C901`, `B006`, `UP031`, `E722` ×2, `SIM115`, `F841`) | 0 (`ruff check src tests` и `ruff format --check src tests`) |
| Макс. цикломатическая сложность (`radon cc`) | `D (26)` (`calc_and_print_order`), среднее `C (11.67)` | `B (8)` (`run_cli`), среднее `A (2.5)` |
| Количество модулей | 1 (`delivery_service.py`) | 7 (`__init__.py`, `models.py`, `strategies.py`, `repository.py`, `service.py`, `web_app.py`, `cli.py`) |

## Установка и запуск проверок

```bash
python -m venv .venv
# Активация .venv (Linux/macOS: source .venv/bin/activate | Windows PS: Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass; .\.venv\Scripts\Activate.ps1)
pip install -e . --no-build-isolation pytest pytest-playwright ruff radon playwright
playwright install chromium

# Запуск CLI-приложения
python -m delivery_app.cli

# Установка pre-commit hook (Quality Gate)
powershell -ExecutionPolicy Bypass -File scripts/install_hooks.ps1

# Проверки качества и тесты
ruff check src tests
ruff format --check src tests
pytest
