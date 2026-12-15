from selenium.webdriver.common.by import By
from base_page import BasePage


class LoginPage(BasePage):
    """Page object for saucedemo.com login."""

    URL = "https://www.saucedemo.com/"

    _USERNAME     = (By.ID, "user-name")
    _PASSWORD     = (By.ID, "password")
    _SUBMIT       = (By.ID, "login-button")
    _ERROR_MSG    = (By.CSS_SELECTOR, "[data-test='error']")

    def open(self):
        self.navigate(self.URL)
        return self

    def login(self, username: str, password: str):
        self.type(self._USERNAME, username)
        self.type(self._PASSWORD, password)
        self.click(self._SUBMIT)
        return self

    def error_message(self) -> str:
        try:
            return self.get_text(self._ERROR_MSG)
        except Exception:
            return ""

    def is_logged_in(self) -> bool:
        return "/inventory.html" in self.current_url
