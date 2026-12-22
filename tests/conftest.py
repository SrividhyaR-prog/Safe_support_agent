import sys
import pathlib

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from support_agent import store


@pytest.fixture(autouse=True)
def fake_store(tmp_path, monkeypatch):
    monkeypatch.setattr(store, "QUEUE_FILE", str(tmp_path / "refund_queue.json"))
    monkeypatch.setattr(store, "ORDERS", {
        "A1": {"total": 20.00, "status": "delivered", "days_since_delivery": 5},
        "B1": {"total": 120.00, "status": "delivered", "days_since_delivery": 5},
        "C1": {"total": 50.00, "status": "delivered", "days_since_delivery": 5},
    })
    return store
