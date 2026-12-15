from selenium.webdriver.common.by import By
from base_page import BasePage


class CartPage(BasePage):
    """Page object for the SauceDemo cart page."""

    _CART_ITEMS     = (By.CLASS_NAME, "cart_item")
    _CHECKOUT_BTN   = (By.ID, "checkout")
    _CONTINUE_BTN   = (By.ID, "continue-shopping")

    def cart_item_count(self) -> int:
        return len(self.driver.find_elements(*self._CART_ITEMS))

    def proceed_to_checkout(self):
        self.click(self._CHECKOUT_BTN)
        return self

    def is_on_cart_page(self) -> bool:
        return "/cart.html" in self.current_url
