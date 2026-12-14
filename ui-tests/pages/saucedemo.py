"""Page objects for https://www.saucedemo.com (a practice shop made for testers).

A page object keeps the locators and the clicks in one place, so the tests read like plain steps.
"""
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait

BASE_URL = "https://www.saucedemo.com"


class LoginPage:
    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 15)

    def open(self):
        self.driver.get(BASE_URL)
        self.wait.until(EC.visibility_of_element_located((By.ID, "login-button")))
        return self

    def login(self, username, password):
        self.driver.find_element(By.ID, "user-name").send_keys(username)
        self.driver.find_element(By.ID, "password").send_keys(password)
        self.driver.find_element(By.ID, "login-button").click()

    def error_text(self):
        element = self.wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, "[data-test='error']")))
        return element.text


class InventoryPage:
    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 15)

    def title(self):
        return self.wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, ".title"))).text

    def product_count(self):
        return len(self.driver.find_elements(By.CSS_SELECTOR, ".inventory_item"))

    def add_to_cart(self, product_slug):
        self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, f"[data-test='add-to-cart-{product_slug}']"))).click()

    def remove_from_cart(self, product_slug):
        self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, f"[data-test='remove-{product_slug}']"))).click()

    def cart_badge_text(self):
        badges = self.driver.find_elements(By.CSS_SELECTOR, ".shopping_cart_badge")
        return badges[0].text if badges else ""

    def wait_for_cart_badge(self, expected):
        """Wait until the cart badge shows the expected text ("" means no badge)."""
        self.wait.until(lambda driver: self.cart_badge_text() == expected)
        return self.cart_badge_text()

    def sort_by(self, value):
        """value is one of: az, za, lohi, hilo"""
        Select(self.driver.find_element(By.CSS_SELECTOR, "[data-test='product-sort-container']")).select_by_value(value)

    def prices(self):
        texts = [e.text for e in self.driver.find_elements(By.CSS_SELECTOR, ".inventory_item_price")]
        return [float(text.replace("$", "")) for text in texts]

    def names(self):
        return [e.text for e in self.driver.find_elements(By.CSS_SELECTOR, ".inventory_item_name")]

    def open_cart(self):
        self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, ".shopping_cart_link"))).click()
        return CartPage(self.driver)

    def logout(self):
        self.driver.find_element(By.ID, "react-burger-menu-btn").click()
        self.wait.until(EC.element_to_be_clickable((By.ID, "logout_sidebar_link"))).click()


class CartPage:
    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 15)

    def item_names(self):
        self.wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, ".cart_list")))
        return [e.text for e in self.driver.find_elements(By.CSS_SELECTOR, ".inventory_item_name")]

    def checkout(self):
        self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "[data-test='checkout']"))).click()
        return CheckoutPage(self.driver)


class CheckoutPage:
    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 15)

    def fill_details(self, first, last, postal):
        self.wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, "[data-test='firstName']")))
        self.driver.find_element(By.CSS_SELECTOR, "[data-test='firstName']").send_keys(first)
        self.driver.find_element(By.CSS_SELECTOR, "[data-test='lastName']").send_keys(last)
        self.driver.find_element(By.CSS_SELECTOR, "[data-test='postalCode']").send_keys(postal)

    def continue_(self):
        self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "[data-test='continue']"))).click()

    def finish(self):
        self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "[data-test='finish']"))).click()

    def error_text(self):
        return self.wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, "[data-test='error']"))).text

    def confirmation_text(self):
        return self.wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, ".complete-header"))).text
