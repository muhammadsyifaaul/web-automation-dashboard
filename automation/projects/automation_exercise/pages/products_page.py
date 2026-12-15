from selenium.webdriver.common.by import By
from base_page import BasePage


class ProductsPage(BasePage):
    """Page object for automationexercise.com /products."""

    _PRODUCTS_HEADING  = (By.CSS_SELECTOR, ".features_items h2.title")
    _ALL_PRODUCTS       = (By.CSS_SELECTOR, ".product-image-wrapper")
    _SEARCH_INPUT       = (By.ID, "search_product")
    _SEARCH_BUTTON      = (By.ID, "submit_search")
    _SEARCHED_HEADING   = (By.CSS_SELECTOR, ".features_items h2.title")
    _PRODUCT_NAMES      = (By.CSS_SELECTOR, ".productinfo p")

    def is_on_products_page(self) -> bool:
        return "/products" in self.current_url

    def product_count(self) -> int:
        return len(self.driver.find_elements(*self._ALL_PRODUCTS))

    def search(self, term: str):
        self.type(self._SEARCH_INPUT, term)
        self.click(self._SEARCH_BUTTON)
        return self

    def search_result_names(self) -> list:
        return [el.text for el in self.driver.find_elements(*self._PRODUCT_NAMES)]

    def search_results_count(self) -> int:
        return len(self.driver.find_elements(*self._ALL_PRODUCTS))
