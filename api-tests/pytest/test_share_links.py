"""The public statement link: works without a key, shows only that customer, and can be switched off."""
from conftest import Api, MONTH, statement


def test_share_link_shows_the_statement_without_a_key(api, customer, subscription):
    share = api.post(f"/api/customers/{customer['id']}/share")
    assert share.status_code == 200
    token = share.json()["token"]
    assert len(token) == 32                                  # 128-bit random value in hex
    assert share.json()["url"] == f"/s.html?t={token}"

    public = Api(key=None).get(f"/api/public/{token}/statement", params={"month": MONTH})
    assert public.status_code == 200
    assert public.json()["customerName"] == customer["name"]
    assert public.json()["bill"]["total"] == statement(api, customer["id"])["bill"]["total"]


def test_asking_for_a_share_link_twice_returns_the_same_link(api, customer):
    first = api.post(f"/api/customers/{customer['id']}/share").json()["token"]
    second = api.post(f"/api/customers/{customer['id']}/share").json()["token"]
    assert first == second


def test_customer_shows_that_a_link_exists(api, customer):
    assert api.get(f"/api/customers/{customer['id']}").json()["hasShareLink"] is False
    api.post(f"/api/customers/{customer['id']}/share")
    assert api.get(f"/api/customers/{customer['id']}").json()["hasShareLink"] is True


def test_stopping_sharing_disables_the_link(api, customer):
    token = api.post(f"/api/customers/{customer['id']}/share").json()["token"]
    assert api.delete(f"/api/customers/{customer['id']}/share").status_code == 204
    assert Api(key=None).get(f"/api/public/{token}/statement").status_code == 404


def test_two_customers_get_different_links(api, customer):
    other = api.post("/api/customers", {"name": "QA Other Customer"}).json()
    try:
        a = api.post(f"/api/customers/{customer['id']}/share").json()["token"]
        b = api.post(f"/api/customers/{other['id']}/share").json()["token"]
        assert a != b
    finally:
        api.delete(f"/api/customers/{other['id']}")


def test_unknown_token_returns_404(no_key_api):
    assert no_key_api.get("/api/public/00000000000000000000000000000000/statement").status_code == 404


def test_public_link_with_bad_month_returns_400(api, customer):
    token = api.post(f"/api/customers/{customer['id']}/share").json()["token"]
    assert Api(key=None).get(f"/api/public/{token}/statement", params={"month": "nope"}).status_code == 400


def test_the_owner_pages_are_not_reachable_with_a_share_token(api, customer):
    token = api.post(f"/api/customers/{customer['id']}/share").json()["token"]
    # a share token must never work as an owner key
    assert Api(key=token).get("/api/customers").status_code == 401
