"""Authentication and customer endpoints: status codes, validation and boundary values."""
import uuid

import pytest


def unique(prefix="QA Test"):
    return f"{prefix} {uuid.uuid4().hex[:8]}"


# ------------------------------------------------------------------ health and the owner key
def test_health_is_public(no_key_api):
    response = no_key_api.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_request_without_key_returns_401(no_key_api):
    response = no_key_api.get("/api/customers")
    assert response.status_code == 401
    assert "key" in response.json()["error"].lower()


def test_request_with_wrong_key_returns_401(api):
    from conftest import Api
    response = Api(key="definitely-wrong").get("/api/customers")
    assert response.status_code == 401


def test_request_with_correct_key_returns_200(api):
    response = api.get("/api/customers")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


# ------------------------------------------------------------------ creating customers
def test_create_customer_returns_201_with_id_and_location(api):
    name = unique()
    response = api.post("/api/customers", {"name": name, "phone": "98765 43210", "address": "Hosur"})
    try:
        assert response.status_code == 201
        body = response.json()
        assert body["name"] == name
        assert body["phone"] == "98765 43210"
        assert body["hasShareLink"] is False
        assert body["subscriptions"] == []
        assert response.headers["Location"] == f"/api/customers/{body['id']}"
    finally:
        api.delete(f"/api/customers/{response.json()['id']}")


def test_customer_name_extra_spaces_are_cleaned(api):
    tag = uuid.uuid4().hex[:8]
    response = api.post("/api/customers", {"name": f"   QA    Spaces   {tag}  "})
    try:
        assert response.status_code == 201
        assert response.json()["name"] == f"QA Spaces {tag}"
    finally:
        api.delete(f"/api/customers/{response.json()['id']}")


@pytest.mark.parametrize("name", ["", "   ", None])
def test_customer_without_name_returns_400(api, name):
    response = api.post("/api/customers", {"name": name})
    assert response.status_code == 400
    assert "name" in response.json()["errors"]


def test_customer_name_of_60_characters_is_accepted(api):
    response = api.post("/api/customers", {"name": "A" * 60})      # boundary: the longest valid name
    try:
        assert response.status_code == 201
    finally:
        if response.status_code == 201:
            api.delete(f"/api/customers/{response.json()['id']}")


def test_customer_name_of_61_characters_returns_400(api):
    response = api.post("/api/customers", {"name": "A" * 61})      # boundary: one more than allowed
    assert response.status_code == 400
    assert "60" in response.json()["errors"]["name"][0]


@pytest.mark.parametrize("phone", ["abc123", "98765#43210", "1" * 21])
def test_customer_invalid_phone_returns_400(api, phone):
    response = api.post("/api/customers", {"name": unique(), "phone": phone})
    assert response.status_code == 400
    assert "phone" in response.json()["errors"]


def test_customer_address_of_201_characters_returns_400(api):
    response = api.post("/api/customers", {"name": unique(), "address": "x" * 201})
    assert response.status_code == 400
    assert "address" in response.json()["errors"]


# ------------------------------------------------------------------ reading, updating, deleting
def test_get_customer_by_id(api, customer):
    response = api.get(f"/api/customers/{customer['id']}")
    assert response.status_code == 200
    assert response.json()["name"] == customer["name"]


def test_get_unknown_customer_returns_404(api):
    response = api.get("/api/customers/999999999")
    assert response.status_code == 404
    assert "not found" in response.json()["error"].lower()


def test_update_customer(api, customer):
    new_name = unique("QA Renamed")
    response = api.put(f"/api/customers/{customer['id']}", {"name": new_name, "phone": "98765 43210"})
    assert response.status_code == 200
    assert response.json()["name"] == new_name
    assert api.get(f"/api/customers/{customer['id']}").json()["phone"] == "98765 43210"


def test_update_customer_with_empty_name_returns_400(api, customer):
    response = api.put(f"/api/customers/{customer['id']}", {"name": ""})
    assert response.status_code == 400


def test_delete_customer_then_get_returns_404(api):
    created = api.post("/api/customers", {"name": unique()}).json()
    assert api.delete(f"/api/customers/{created['id']}").status_code == 204
    assert api.get(f"/api/customers/{created['id']}").status_code == 404


def test_delete_unknown_customer_returns_404(api):
    assert api.delete("/api/customers/999999999").status_code == 404


def test_new_customer_appears_in_the_list(api, customer):
    names = [c["name"] for c in api.get("/api/customers").json()]
    assert customer["name"] in names
