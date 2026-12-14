"""Selenium setup shared by all UI tests.

Run with a visible browser:   pytest
Run without a window (CI):    HEADLESS=1 pytest
"""
import os

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait


@pytest.fixture()
def driver():
    options = Options()
    if os.environ.get("HEADLESS") == "1":
        options.add_argument("--headless=new")
    options.add_argument("--window-size=1366,900")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    # saucedemo shows a Chrome password-manager pop-up otherwise
    options.add_experimental_option("prefs", {
        "credentials_enable_service": False,
        "profile.password_manager_enabled": False,
        "profile.password_manager_leak_detection": False,
    })
    browser = webdriver.Chrome(options=options)   # Selenium Manager downloads the matching driver
    browser.implicitly_wait(0)                    # only explicit waits, so failures are easy to read
    yield browser
    browser.quit()


@pytest.fixture()
def wait(driver):
    return WebDriverWait(driver, 15)


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Save a screenshot when a UI test fails, so the failure is easy to explain."""
    outcome = yield
    report = outcome.get_result()
    driver = item.funcargs.get("driver")
    if report.when == "call" and report.failed and driver is not None:
        os.makedirs("screenshots", exist_ok=True)
        driver.save_screenshot(os.path.join("screenshots", f"{item.name}.png"))
