"""Subscriptions, price changes, skipped and extra days, payments and the monthly statement.

All bills are for March 2026 (31 days) so the expected numbers never change.
Milk is 1 litre a day at Rs 50, so a full month is 31 x 50 = 1550.
"""
import pytest
from conftest import MONTH, MONTH_START, statement


# ------------------------------------------------------------------ creating a subscription
def test_create_subscription_returns_201_with_first_price(api, subscription):
    assert subscription["productName"] == "Milk"
    assert subscription["currentPrice"] == pytest.approx(50)
    assert len(subscription["prices"]) == 1
    assert subscription["prices"][0]["effectiveFrom"] == MONTH_START


def _new_subscription(overrides):
    body = {"productName": "Milk", "unit": "litre", "defaultQuantity": 1, "unitPrice": 50,
            "deliveryDays": ["Mon"], "startDate": MONTH_START}
    body.update(overrides)
    return body


@pytest.mark.parametrize("overrides, field", [
    ({"productName": ""}, "productName"),
    ({"unit": ""}, "unit"),
    ({"unitPrice": 0}, "unitPrice"),                    # boundary: price must be more than 0
    ({"unitPrice": -5}, "unitPrice"),
    ({"unitPrice": 100001}, "unitPrice"),               # boundary: one more than the maximum
    ({"unitPrice": 1.234}, "unitPrice"),                # more than 2 decimal places
    ({"defaultQuantity": -1}, "defaultQuantity"),
    ({"defaultQuantity": 100.001}, "defaultQuantity"),  # just over the maximum
    ({"defaultQuantity": 1.2345}, "defaultQuantity"),   # more than 3 decimal places
    ({"deliveryDays": ["Funday"]}, "deliveryDays"),
    ({"endDate": "2026-02-28"}, "endDate"),             # ends before it starts
    ({"startDate": "1999-12-31"}, "startDate"),         # before the allowed range
])
def test_invalid_subscription_returns_400(api, customer, overrides, field):
    response = api.post(f"/api/customers/{customer['id']}/subscriptions", _new_subscription(overrides))
    assert response.status_code == 400, response.text
    assert field in response.json()["errors"]


@pytest.mark.parametrize("overrides", [
    {"defaultQuantity": 0},       # boundary: zero is allowed
    {"defaultQuantity": 100},     # boundary: the maximum
    {"unitPrice": 0.01},          # boundary: the smallest price
    {"unitPrice": 100000},        # boundary: the largest price
    {"endDate": MONTH_START},     # starts and ends on the same day
])
def test_valid_boundary_subscription_is_accepted(api, customer, overrides):
    response = api.post(f"/api/customers/{customer['id']}/subscriptions", _new_subscription(overrides))
    assert response.status_code == 201, response.text


def test_subscription_for_unknown_customer_returns_404(api):
    response = api.post("/api/customers/999999999/subscriptions", _new_subscription({}))
    assert response.status_code == 404


# ------------------------------------------------------------------ the monthly bill
def test_full_month_bill(api, customer, subscription):
    result = statement(api, customer["id"])
    assert result["previousBalance"] == pytest.approx(0)
    assert len(result["bill"]["lines"]) == 1
    line = result["bill"]["lines"][0]
    assert line["daysDelivered"] == 31
    assert line["amount"] == pytest.approx(1550)
    assert result["bill"]["total"] == pytest.approx(1550)
    assert result["closingBalance"] == pytest.approx(1550)


def test_skipping_a_day_reduces_the_bill(api, customer, subscription):
    response = api.put(f"/api/subscriptions/{subscription['id']}/days/2026-03-05", {"quantity": 0})
    assert response.status_code == 200
    result = statement(api, customer["id"])
    line = result["bill"]["lines"][0]
    assert line["daysSkipped"] == 1
    assert result["bill"]["total"] == pytest.approx(30 * 50)


def test_extra_quantity_on_a_day_increases_the_bill(api, customer, subscription):
    api.put(f"/api/subscriptions/{subscription['id']}/days/2026-03-06", {"quantity": 3})
    result = statement(api, customer["id"])
    assert result["bill"]["total"] == pytest.approx((30 * 1 + 3) * 50)


def test_deleting_a_day_change_restores_the_bill(api, customer, subscription):
    day_url = f"/api/subscriptions/{subscription['id']}/days/2026-03-05"
    api.put(day_url, {"quantity": 0})
    assert api.delete(day_url).status_code == 204
    assert statement(api, customer["id"])["bill"]["total"] == pytest.approx(1550)


def test_deleting_a_day_that_was_never_changed_returns_404(api, subscription):
    assert api.delete(f"/api/subscriptions/{subscription['id']}/days/2026-03-09").status_code == 404


def test_day_outside_the_subscription_returns_400(api, subscription):
    response = api.put(f"/api/subscriptions/{subscription['id']}/days/2020-01-01", {"quantity": 1})
    assert response.status_code == 400
    assert "date" in response.json()["errors"]


@pytest.mark.parametrize("quantity", [-1, 100.001, 1.2345])
def test_invalid_day_quantity_returns_400(api, subscription, quantity):
    response = api.put(f"/api/subscriptions/{subscription['id']}/days/2026-03-05", {"quantity": quantity})
    assert response.status_code == 400
    assert "quantity" in response.json()["errors"]


def test_price_change_in_the_middle_of_the_month_splits_the_bill(api, customer, subscription):
    response = api.post(f"/api/subscriptions/{subscription['id']}/prices",
                        {"unitPrice": 54, "effectiveFrom": "2026-03-17"})
    assert response.status_code == 201
    result = statement(api, customer["id"])
    lines = result["bill"]["lines"]
    assert [line["unitPrice"] for line in lines] == [pytest.approx(50), pytest.approx(54)]
    assert [line["daysDelivered"] for line in lines] == [16, 15]
    assert [line["amount"] for line in lines] == [pytest.approx(800), pytest.approx(810)]
    assert result["bill"]["total"] == pytest.approx(1610)


def test_second_price_on_the_same_date_returns_409(api, subscription):
    # the first price already starts on 1 March
    response = api.post(f"/api/subscriptions/{subscription['id']}/prices",
                        {"unitPrice": 60, "effectiveFrom": MONTH_START})
    assert response.status_code == 409


def test_price_before_the_subscription_starts_returns_400(api, subscription):
    response = api.post(f"/api/subscriptions/{subscription['id']}/prices",
                        {"unitPrice": 60, "effectiveFrom": "2026-02-01"})
    assert response.status_code == 400
    assert "effectiveFrom" in response.json()["errors"]


def test_each_bill_line_is_rounded_once_with_halves_up(api, customer):
    # 0.5 x Rs 0.25 for one day is 0.125, which must round up to 0.13
    created = api.post(f"/api/customers/{customer['id']}/subscriptions", {
        "productName": "Rounding", "unit": "piece", "defaultQuantity": 0.5, "unitPrice": 0.25,
        "deliveryDays": ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
        "startDate": MONTH_START, "endDate": MONTH_START}).json()
    assert created["id"]
    assert statement(api, customer["id"])["bill"]["total"] == pytest.approx(0.13)


def test_calendar_lists_every_day_of_the_month(api, subscription):
    response = api.get(f"/api/subscriptions/{subscription['id']}/calendar", params={"month": MONTH})
    assert response.status_code == 200
    days = response.json()
    assert len(days) == 31
    assert days[0]["date"] == "2026-03-01" and days[-1]["date"] == "2026-03-31"
    assert all(day["quantity"] == 1 for day in days)


@pytest.mark.parametrize("month", ["2026-13", "2026-00", "abc", "2026-3", "1999-12"])
def test_statement_with_bad_month_returns_400(api, customer, month):
    response = api.get(f"/api/customers/{customer['id']}/statement", params={"month": month})
    assert response.status_code == 400
    assert "month" in response.json()["errors"]


def test_unpaid_bill_is_carried_into_the_next_month(api, customer, subscription):
    april = statement(api, customer["id"], month="2026-04")
    assert april["previousBalance"] == pytest.approx(1550)          # all of March is unpaid
    assert april["closingBalance"] == pytest.approx(1550 + 30 * 50)  # plus April's 30 days


# ------------------------------------------------------------------ payments
def test_payment_reduces_the_closing_balance(api, customer, subscription):
    response = api.post(f"/api/customers/{customer['id']}/payments",
                        {"amount": 500, "date": "2026-03-10", "note": "UPI"})
    assert response.status_code == 201
    assert response.json()["note"] == "UPI"
    result = statement(api, customer["id"])
    assert result["totalPaid"] == pytest.approx(500)
    assert result["closingBalance"] == pytest.approx(1050)


def test_overpayment_gives_a_credit(api, customer, subscription):
    api.post(f"/api/customers/{customer['id']}/payments", {"amount": 2000, "date": "2026-03-31"})
    assert statement(api, customer["id"])["closingBalance"] == pytest.approx(-450)


@pytest.mark.parametrize("amount", [0, -10, 10000001, 12.345])
def test_invalid_payment_amount_returns_400(api, customer, amount):
    response = api.post(f"/api/customers/{customer['id']}/payments", {"amount": amount, "date": "2026-03-10"})
    assert response.status_code == 400
    assert "amount" in response.json()["errors"]


def test_payment_note_of_101_characters_returns_400(api, customer):
    response = api.post(f"/api/customers/{customer['id']}/payments",
                        {"amount": 10, "date": "2026-03-10", "note": "n" * 101})
    assert response.status_code == 400
    assert "note" in response.json()["errors"]


def test_deleting_a_payment_restores_the_balance(api, customer, subscription):
    payment = api.post(f"/api/customers/{customer['id']}/payments",
                       {"amount": 500, "date": "2026-03-10"}).json()
    assert api.delete(f"/api/customers/{customer['id']}/payments/{payment['id']}").status_code == 204
    assert statement(api, customer["id"])["closingBalance"] == pytest.approx(1550)


def test_deleting_an_unknown_payment_returns_404(api, customer):
    assert api.delete(f"/api/customers/{customer['id']}/payments/999999").status_code == 404


def test_deleting_a_customer_removes_their_subscriptions(api, customer, subscription):
    api.delete(f"/api/customers/{customer['id']}")
    assert api.get(f"/api/subscriptions/{subscription['id']}/calendar", params={"month": MONTH}).status_code == 404
