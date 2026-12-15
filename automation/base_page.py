import time
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from utils import resize_and_encode_screenshot


class BasePage:
    """
    Base Page Object Model class.
    Provides common browser interaction helpers and screenshot utilities.
    """

    DEFAULT_TIMEOUT = 10

    def __init__(self, driver):
        self.driver = driver

    # ------------------------------------------------------------------ #
    #  Element interaction
    # ------------------------------------------------------------------ #

    def find(self, locator, timeout=None):
        t = timeout or self.DEFAULT_TIMEOUT
        return WebDriverWait(self.driver, t).until(
            EC.presence_of_element_located(locator)
        )

    def find_clickable(self, locator, timeout=None):
        t = timeout or self.DEFAULT_TIMEOUT
        return WebDriverWait(self.driver, t).until(
            EC.element_to_be_clickable(locator)
        )

    def click(self, locator, timeout=None):
        self.find_clickable(locator, timeout).click()

    def type(self, locator, text, timeout=None):
        el = self.find(locator, timeout)
        el.clear()
        el.send_keys(text)

    def get_text(self, locator, timeout=None):
        return self.find(locator, timeout).text

    def is_visible(self, locator, timeout=5):
        try:
            WebDriverWait(self.driver, timeout).until(
                EC.visibility_of_element_located(locator)
            )
            return True
        except TimeoutException:
            return False

    def wait_for_url_contains(self, fragment, timeout=None):
        t = timeout or self.DEFAULT_TIMEOUT
        WebDriverWait(self.driver, t).until(EC.url_contains(fragment))

    # ------------------------------------------------------------------ #
    #  Navigation
    # ------------------------------------------------------------------ #

    def navigate(self, url):
        self.driver.get(url)

    @property
    def current_url(self):
        return self.driver.current_url

    @property
    def page_source(self):
        return self.driver.page_source

    # ------------------------------------------------------------------ #
    #  Screenshot helpers
    # ------------------------------------------------------------------ #

    def screenshot(self) -> str:
        """Capture and return a base64-encoded, resized PNG screenshot."""
        return resize_and_encode_screenshot(self.driver)

    def screenshot_on_fail(self, result: dict) -> dict:
        """
        Always capture a screenshot regardless of PASS or FAIL.
        Sets screenshotBase64 and screenshotType ('pass' | 'fail') on the result dict.
        screenshotType lets the frontend display the correct label and badge colour.
        """
        try:
            result["screenshotBase64"] = self.screenshot()
            result["screenshotType"] = "pass" if result.get("status") == "PASS" else "fail"
        except Exception:
            result["screenshotBase64"] = ""
            result["screenshotType"] = "fail"
        return result
