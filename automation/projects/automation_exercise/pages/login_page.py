from selenium.webdriver.common.by import By
from base_page import BasePage


class LoginPage(BasePage):
    """Page object for automationexercise.com /login — handles both login and signup forms."""

    # --- Login form ---
    _LOGIN_EMAIL    = (By.CSS_SELECTOR, "input[data-qa='login-email']")
    _LOGIN_PASSWORD = (By.CSS_SELECTOR, "input[data-qa='login-password']")
    _LOGIN_BUTTON   = (By.CSS_SELECTOR, "button[data-qa='login-button']")
    _LOGIN_ERROR    = (By.CSS_SELECTOR, "p[style*='color: red']")

    # --- Signup form ---
    _SIGNUP_NAME    = (By.CSS_SELECTOR, "input[data-qa='signup-name']")
    _SIGNUP_EMAIL   = (By.CSS_SELECTOR, "input[data-qa='signup-email']")
    _SIGNUP_BUTTON  = (By.CSS_SELECTOR, "button[data-qa='signup-button']")
    _SIGNUP_ERROR   = (By.CSS_SELECTOR, "p[style*='color: red']")

    # --- Headings ---
    _LOGIN_HEADING  = (By.CSS_SELECTOR, ".login-form h2")
    _SIGNUP_HEADING = (By.CSS_SELECTOR, ".signup-form h2")

    def login(self, email: str, password: str):
        self.type(self._LOGIN_EMAIL, email)
        self.type(self._LOGIN_PASSWORD, password)
        self.click(self._LOGIN_BUTTON)
        return self

    def signup_enter_name_email(self, name: str, email: str):
        self.type(self._SIGNUP_NAME, name)
        self.type(self._SIGNUP_EMAIL, email)
        self.click(self._SIGNUP_BUTTON)
        return self

    def login_error(self) -> str:
        try:
            return self.get_text(self._LOGIN_ERROR)
        except Exception:
            return ""

    def signup_error(self) -> str:
        try:
            return self.get_text(self._SIGNUP_ERROR)
        except Exception:
            return ""

    def login_heading_visible(self) -> bool:
        return self.is_visible(self._LOGIN_HEADING)

    def signup_heading_visible(self) -> bool:
        return self.is_visible(self._SIGNUP_HEADING)
