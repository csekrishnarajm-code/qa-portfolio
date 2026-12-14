"""UI tests for the practice shop https://www.saucedemo.com.

Test users are published on the site's own login page: standard_user, locked_out_user (password secret_sauce).
"""
import pytest
from selenium.webdriver.support import expected_conditions as EC

from pages.saucedemo import BASE_URL, InventoryPage, LoginPage

pytestmark = pytest.mark.saucedemo

PASSWORD = "secret_sauce"
BACKPACK = "sauce-labs-backpack"


@pytest.fixture()
def inventory(driver):
    LoginPage(driver).open().login("standard_user", PASSWORD)
    page = InventoryPage(driver)
    assert page.title() == "Products"
    return page


# ---------------------------------------------------------------- login
def test_valid_login_opens_the_products_page(driver):
    LoginPage(driver).open().login("standard_user", PASSWORD)
    page = InventoryPage(driver)
    assert page.title() == "Products"
    assert "/inventory.html" in driver.current_url
    assert page.product_count() == 6


def test_wrong_password_shows_an_error(driver):
    login = LoginPage(driver).open()
    login.login("standard_user", "wrong_password")
    assert "Username and password do not match" in login.error_text()
    assert "/inventory.html" not in driver.current_url


def test_locked_out_user_cannot_log_in(driver):
    login = LoginPage(driver).open()
    login.login("locked_out_user", PASSWORD)
    assert "locked out" in login.error_text().lower()


def test_empty_username_shows_a_required_message(driver):
    login = LoginPage(driver).open()
    login.login("", PASSWORD)
    assert "Username is required" in login.error_text()


def test_empty_password_shows_a_required_message(driver):
    login = LoginPage(driver).open()
    login.login("standard_user", "")
    assert "Password is required" in login.error_text()


def test_logout_returns_to_the_login_page(driver, inventory):
    inventory.logout()
    assert LoginPage(driver).wait.until(EC.url_to_be(BASE_URL + "/"))


def test_products_page_cannot_be_opened_without_logging_in(driver):
    driver.get(BASE_URL + "/inventory.html")
    login = LoginPage(driver)
    assert "You can only access '/inventory.html' when you are logged in" in login.error_text()


# ---------------------------------------------------------------- products and cart
def test_sort_by_price_low_to_high(inventory):
    inventory.sort_by("lohi")
    prices = inventory.prices()
    assert prices == sorted(prices)


def test_sort_by_price_high_to_low(inventory):
    inventory.sort_by("hilo")
    prices = inventory.prices()
    assert prices == sorted(prices, reverse=True)


def test_sort_by_name_z_to_a(inventory):
    inventory.sort_by("za")
    names = inventory.names()
    assert names == sorted(names, reverse=True)


def test_adding_a_product_updates_the_cart_badge(inventory):
    assert inventory.cart_badge_text() == ""
    inventory.add_to_cart(BACKPACK)
    assert inventory.wait_for_cart_badge("1") == "1"


def test_removing_a_product_clears_the_cart_badge(inventory):
    inventory.add_to_cart(BACKPACK)
    inventory.wait_for_cart_badge("1")
    inventory.remove_from_cart(BACKPACK)
    assert inventory.wait_for_cart_badge("") == ""


def test_the_cart_shows_the_product_that_was_added(inventory):
    inventory.add_to_cart(BACKPACK)
    cart = inventory.open_cart()
    assert cart.item_names() == ["Sauce Labs Backpack"]


# ---------------------------------------------------------------- checkout
def test_complete_checkout_shows_the_thank_you_message(inventory):
    inventory.add_to_cart(BACKPACK)
    checkout = inventory.open_cart().checkout()
    checkout.fill_details("Krishnaraj", "M", "635109")
    checkout.continue_()
    checkout.finish()
    assert checkout.confirmation_text() == "Thank you for your order!"


@pytest.mark.parametrize("first, last, postal, message", [
    ("", "M", "635109", "First Name is required"),
    ("Krishnaraj", "", "635109", "Last Name is required"),
    ("Krishnaraj", "M", "", "Postal Code is required"),
])
def test_checkout_with_a_missing_field_shows_an_error(inventory, first, last, postal, message):
    inventory.add_to_cart(BACKPACK)
    checkout = inventory.open_cart().checkout()
    checkout.fill_details(first, last, postal)
    checkout.continue_()
    assert message in checkout.error_text()
