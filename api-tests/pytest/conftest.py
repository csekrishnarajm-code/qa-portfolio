"""Shared setup for the DoodhDiary API tests.

By default the tests talk to a local copy of the app (demo mode, key "dev-key").
To test another copy, set two environment variables first:

    BASE_URL=https://your-app.onrender.com
    API_KEY=your-owner-key

Every test creates its own customer and deletes it at the end, so tests never depend on each other
and never touch real data.
"""
import os
import uuid

import pytest
import requests

BASE_URL = os.environ.get("BASE_URL", "http://127.0.0.1:5080").rstrip("/")
API_KEY = os.environ.get("API_KEY", "dev-key")

# A month in the past, so the expected bills never change with today's date.
MONTH = "2026-03"          # 31 days
MONTH_START = "2026-03-01"


class Api:
    """A tiny wrapper that adds the owner key and the base address."""

    def __init__(self, key=API_KEY):
        self.session = requests.Session()
        self.key = key

    def request(self, method, path, **kwargs):
        headers = kwargs.pop("headers", {})
        if self.key:
            headers.setdefault("X-Api-Key", self.key)
        return self.session.request(method, BASE_URL + path, headers=headers, timeout=60, **kwargs)

    def get(self, path, **kw):
        return self.request("GET", path, **kw)

    def post(self, path, body=None, **kw):
        return self.request("POST", path, json=body, **kw)

    def put(self, path, body=None, **kw):
        return self.request("PUT", path, json=body, **kw)

    def delete(self, path, **kw):
        return self.request("DELETE", path, **kw)


@pytest.fixture(scope="session")
def api():
    return Api()


@pytest.fixture()
def no_key_api():
    return Api(key=None)


@pytest.fixture()
def customer(api):
    """A fresh customer, removed after the test."""
    response = api.post("/api/customers", {"name": f"QA Test {uuid.uuid4().hex[:8]}"})
    assert response.status_code == 201, response.text
    created = response.json()
    yield created
    api.delete(f"/api/customers/{created['id']}")


@pytest.fixture()
def subscription(api, customer):
    """Milk, 1 litre every day at Rs 50, starting on 1 March 2026."""
    response = api.post(f"/api/customers/{customer['id']}/subscriptions", {
        "productName": "Milk", "unit": "litre", "defaultQuantity": 1, "unitPrice": 50,
        "deliveryDays": ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"], "startDate": MONTH_START,
    })
    assert response.status_code == 201, response.text
    return response.json()


def statement(api, customer_id, month=MONTH):
    response = api.get(f"/api/customers/{customer_id}/statement", params={"month": month})
    assert response.status_code == 200, response.text
    return response.json()
