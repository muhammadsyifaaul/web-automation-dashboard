from selenium.webdriver.common.by import By
from base_page import BasePage


class LoginPage(BasePage):
    """Page object for practicetestautomation.com/practice-test-login/"""

    URL = "https://practicetestautomation.com/practice-test-login/"

    # Locators
    _USERNAME   = (By.ID, "username")
    _PASSWORD   = (By.ID, "password")
    _SUBMIT     = (By.ID, "submit")
    _SUCCESS_H1 = (By.TAG_NAME, "h1")
    _ERROR_MSG  = (By.ID, "error")

    def open(self):
        self.navigate(self.URL)
        return self

    def login(self, username: str, password: str):
        self.type(self._USERNAME, username)
        self.type(self._PASSWORD, password)
        self.click(self._SUBMIT)
        return self

    def success_heading(self) -> str:
        return self.get_text(self._SUCCESS_H1)

    def error_message(self) -> str:
        try:
            return self.get_text(self._ERROR_MSG)
        except Exception:
            return ""

    def is_logged_in(self) -> bool:
        try:
            heading = self.success_heading()
            return "Logged In Successfully" in heading
        except Exception:
            return False
