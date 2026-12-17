import json
from dataclasses import asdict
from pathlib import Path

from .models import OrderRecord


class JsonOrderRepository:
    def __init__(self, storage_path: Path) -> None:
        self._storage_path = storage_path

    def save_all(self, records: list[OrderRecord]) -> None:
        self._storage_path.parent.mkdir(parents=True, exist_ok=True)
        payload = [asdict(item) for item in records]
        with self._storage_path.open("w", encoding="utf-8") as file:
            json.dump(payload, file, ensure_ascii=False, indent=2)

    def load_all(self) -> list[OrderRecord]:
        if not self._storage_path.exists():
            return []
        with self._storage_path.open("r", encoding="utf-8") as file:
            raw_items = json.load(file)
        return [OrderRecord(**item) for item in raw_items]
