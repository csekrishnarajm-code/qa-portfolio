"""UI tests for my own DoodhDiary app.

They need the address and the owner key of the copy you want to test:

    DOODH_URL=http://127.0.0.1:5080   DOODH_KEY=dev-key   pytest -m doodhdiary

If DOODH_KEY is not set, these tests are skipped. Each test removes the customer it creates.
"""
import os
import uuid

import pytest
import requests
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

pytestmark = pytest.mark.doodhdiary

URL = os.environ.get("DOODH_URL", "http://127.0.0.1:5080").rstrip("/")
KEY = os.environ.get("DOODH_KEY")

if not KEY:
    pytest.skip("Set DOODH_KEY (and DOODH_URL) to run the DoodhDiary UI tests", allow_module_level=True)


def log_in(driver, wait, key):
    driver.get(URL)
    wait.until(EC.visibility_of_element_located((By.ID, "key"))).send_keys(key)
    driver.find_element(By.CSS_SELECTOR, "#login-form button[type='submit']").click()


@pytest.fixture()
def created_names():
    """Names of customers made by a test. They are deleted afterwards through the API."""
    names = []
    yield names
    headers = {"X-Api-Key": KEY}
    for customer in requests.get(f"{URL}/api/customers", headers=headers, timeout=60).json():
        if customer["name"] in names:
            requests.delete(f"{URL}/api/customers/{customer['id']}", headers=headers, timeout=60)


def test_wrong_key_shows_an_error_and_stays_locked(driver, wait):
    log_in(driver, wait, "definitely-wrong")
    message = wait.until(EC.visibility_of_element_located((By.ID, "login-error")))
    assert "not correct" in message.text
    assert not driver.find_element(By.ID, "app").is_displayed()


def test_correct_key_opens_the_dashboard(driver, wait):
    log_in(driver, wait, KEY)
    wait.until(EC.visibility_of_element_located((By.ID, "add-customer")))
    assert driver.find_element(By.ID, "signout").is_displayed()


def test_lock_button_returns_to_the_login_form(driver, wait):
    log_in(driver, wait, KEY)
    wait.until(EC.element_to_be_clickable((By.ID, "signout"))).click()
    wait.until(EC.visibility_of_element_located((By.ID, "login-form")))


def test_new_customer_appears_in_the_list(driver, wait, created_names):
    name = f"QA UI {uuid.uuid4().hex[:6]}"
    created_names.append(name)
    log_in(driver, wait, KEY)
    wait.until(EC.element_to_be_clickable((By.ID, "add-customer"))).click()
    wait.until(EC.visibility_of_element_located((By.ID, "customer-name"))).send_keys(name)
    driver.find_element(By.CSS_SELECTOR, "#customer-form button[type='submit']").click()
    wait.until(EC.text_to_be_present_in_element((By.ID, "customer-list"), name))
    assert name in driver.find_element(By.ID, "detail").text


def test_customer_name_is_shown_as_text_not_as_html(driver, wait, created_names):
    name = "QA <b>bold</b> test"
    created_names.append(name)
    log_in(driver, wait, KEY)
    wait.until(EC.element_to_be_clickable((By.ID, "add-customer"))).click()
    wait.until(EC.visibility_of_element_located((By.ID, "customer-name"))).send_keys(name)
    driver.find_element(By.CSS_SELECTOR, "#customer-form button[type='submit']").click()
    wait.until(EC.text_to_be_present_in_element((By.CSS_SELECTOR, "#detail h2"), "QA"))
    heading = driver.find_element(By.CSS_SELECTOR, "#detail h2")
    assert heading.text == name
    assert heading.find_elements(By.TAG_NAME, "b") == []


def test_customer_name_field_stops_at_60_characters(driver, wait):
    log_in(driver, wait, KEY)
    wait.until(EC.element_to_be_clickable((By.ID, "add-customer"))).click()
    field = wait.until(EC.visibility_of_element_located((By.ID, "customer-name")))
    field.send_keys("A" * 61)
    assert len(field.get_attribute("value")) == 60
