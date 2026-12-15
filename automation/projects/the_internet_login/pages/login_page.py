from selenium.webdriver.common.by import By
from base_page import BasePage


class LoginPage(BasePage):
    """Page object for the-internet.herokuapp.com/login"""

    URL = "https://the-internet.herokuapp.com/login"

    # Locators
    _USERNAME      = (By.ID, "username")
    _PASSWORD      = (By.ID, "password")
    _SUBMIT        = (By.CSS_SELECTOR, "button[type='submit']")
    _FLASH_MESSAGE = (By.ID, "flash")

    def open(self):
        self.navigate(self.URL)
        return self

    def login(self, username: str, password: str):
        self.type(self._USERNAME, username)
        self.type(self._PASSWORD, password)
        self.click(self._SUBMIT)
        return self

    def flash_message(self) -> str:
        try:
            return self.get_text(self._FLASH_MESSAGE)
        except Exception:
            return ""

    def is_logged_in(self) -> bool:
        return "You logged into a secure area!" in self.flash_message()

    def is_login_failed(self) -> bool:
        return "Your username is invalid!" in self.flash_message() or \
               "Your password is invalid!" in self.flash_message()
