from selenium.webdriver.common.by import By
from base_page import BasePage


class HomePage(BasePage):
    """Page object for automationexercise.com home page."""

    URL = "https://www.automationexercise.com/"

    _SIGNUP_LOGIN_BTN  = (By.CSS_SELECTOR, "a[href='/login']")
    _LOGGED_IN_LABEL   = (By.CSS_SELECTOR, "a[href='/logout'] b")
    _PRODUCTS_LINK     = (By.CSS_SELECTOR, "a[href='/products']")
    _CART_LINK         = (By.CSS_SELECTOR, "a[href='/view_cart']")
    _SUBSCRIPTION_INPUT = (By.ID, "susbscribe_email")
    _SUBSCRIPTION_BTN  = (By.ID, "subscribe")
    _SUBSCRIPTION_MSG  = (By.ID, "success-subscribe")

    def open(self):
        self.navigate(self.URL)
        return self

    def go_to_login(self):
        self.click(self._SIGNUP_LOGIN_BTN)
        return self

    def is_home_page(self) -> bool:
        return self.is_visible((By.CSS_SELECTOR, "section#slider"), timeout=10)

    def logged_in_as(self) -> str:
        """Returns the username shown in 'Logged in as <name>' or empty string."""
        try:
            return self.get_text(self._LOGGED_IN_LABEL)
        except Exception:
            return ""

    def is_logged_in(self) -> bool:
        return bool(self.logged_in_as())

    def go_to_products(self):
        self.click(self._PRODUCTS_LINK)
        return self

    def subscribe(self, email: str) -> str:
        """Enter email into newsletter subscription and return result message."""
        self.type(self._SUBSCRIPTION_INPUT, email)
        self.click(self._SUBSCRIPTION_BTN)
        try:
            return self.get_text(self._SUBSCRIPTION_MSG)
        except Exception:
            return ""
