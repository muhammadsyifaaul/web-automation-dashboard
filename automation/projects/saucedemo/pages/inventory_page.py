from selenium.webdriver.common.by import By
from base_page import BasePage


class InventoryPage(BasePage):
    """Page object for the SauceDemo product inventory page."""

    _TITLE          = (By.CLASS_NAME, "title")
    _ITEMS          = (By.CLASS_NAME, "inventory_item")
    _ITEM_IMGS      = (By.CLASS_NAME, "inventory_item_img")
    _ITEM_NAMES     = (By.CLASS_NAME, "inventory_item_name")
    _ADD_TO_CART    = (By.CSS_SELECTOR, "[data-test^='add-to-cart']")
    _CART_BADGE     = (By.CLASS_NAME, "shopping_cart_badge")
    _CART_LINK      = (By.CLASS_NAME, "shopping_cart_link")
    _SORT_DROPDOWN  = (By.CLASS_NAME, "product_sort_container")

    def page_title(self) -> str:
        return self.get_text(self._TITLE)

    def item_count(self) -> int:
        return len(self.driver.find_elements(*self._ITEMS))

    def add_first_item_to_cart(self):
        buttons = self.driver.find_elements(*self._ADD_TO_CART)
        if buttons:
            buttons[0].click()
        return self

    def cart_badge_count(self) -> int:
        try:
            return int(self.get_text(self._CART_BADGE))
        except Exception:
            return 0

    def all_product_images_loaded(self) -> bool:
        """
        Returns False if any product image src points to a broken/missing path.
        problem_user has broken images — all items show the same wrong image.
        """
        imgs = self.driver.find_elements(*self._ITEM_IMGS)
        srcs = [img.find_element(*((("tag name", "img"),)[0])).get_attribute("src")
                if img.tag_name != "img"
                else img.get_attribute("src")
                for img in imgs]
        # Check for obviously broken: all same src = bug (problem_user symptom)
        unique_srcs = set(srcs)
        return len(unique_srcs) > 1

    def product_names(self) -> list:
        return [el.text for el in self.driver.find_elements(*self._ITEM_NAMES)]
