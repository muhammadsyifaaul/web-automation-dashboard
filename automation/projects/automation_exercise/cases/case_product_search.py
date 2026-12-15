"""
TC-AE-03: Product search returns relevant results for a known keyword,
and returns zero results for a nonsense keyword.

Expected:
  - 'dress' search      → results > 0  (PASS)
  - gibberish search    → results == 0  (PASS — handled gracefully)

Fix note: navigating away from /products between searches caused a Chrome
crash on automationexercise.com (heavy ads). We now stay on the products
page and clear the search field between terms.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))

import time, traceback
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from pages.home_page import HomePage
from pages.products_page import ProductsPage
from data.users import SEARCH_TERM_VALID, SEARCH_TERM_INVALID


def _wait_for_results_to_refresh(driver, previous_count: int, timeout: int = 8):
    """
    Wait until the product grid changes from its previous count
    (indicates the search result has loaded).
    Falls back gracefully if count stays the same.
    """
    try:
        WebDriverWait(driver, timeout).until(
            lambda d: len(d.find_elements(By.CSS_SELECTOR, ".product-image-wrapper")) != previous_count
                      or previous_count == 0
        )
    except Exception:
        pass  # timeout is acceptable — we'll count whatever is there


def run(driver, job=None):
    result = {
        "testName": "[AutomationExercise] TC-03: Product Search — Valid & Invalid Terms",
        "status": "FAIL",
        "message": "",
        "duration": 0,
        "screenshotBase64": "",
        "errorStack": "",
        "browser": driver.name,
        "environment": "local",
    }
    start = time.time()
    home = HomePage(driver)
    products = ProductsPage(driver)
    issues = []

    try:
        # Navigate once to the products page and stay there
        home.open()
        home.go_to_products()

        # Give the page a moment to settle (ads on this site can delay rendering)
        time.sleep(2)

        # ----------------------------------------------------------------
        # Valid search
        # ----------------------------------------------------------------
        products.search(SEARCH_TERM_VALID)
        time.sleep(2)  # let results render
        valid_count = products.search_results_count()

        if valid_count > 0:
            pass  # expected
        else:
            issues.append(
                f"Search for '{SEARCH_TERM_VALID}' returned 0 results — expected at least 1."
            )

        # ----------------------------------------------------------------
        # Invalid search — clear field and re-submit without leaving page
        # ----------------------------------------------------------------
        try:
            search_input = driver.find_element(By.ID, "search_product")
            search_input.clear()
            search_input.send_keys(SEARCH_TERM_INVALID)
            driver.find_element(By.ID, "submit_search").click()
            time.sleep(2)
        except Exception as nav_err:
            issues.append(f"Could not perform second search: {nav_err}")
            raise

        invalid_count = products.search_results_count()

        if invalid_count > 0:
            issues.append(
                f"Search for nonsense term '{SEARCH_TERM_INVALID}' returned "
                f"{invalid_count} result(s) — expected 0."
            )

        # ----------------------------------------------------------------
        # Verdict
        # ----------------------------------------------------------------
        if issues:
            result["status"] = "FAIL"
            result["message"] = " | ".join(issues)
        else:
            result["status"] = "PASS"
            result["message"] = (
                f"Search works correctly: "
                f"'{SEARCH_TERM_VALID}' → {valid_count} result(s), "
                f"'{SEARCH_TERM_INVALID}' → {invalid_count} result(s)."
            )

    except Exception as e:
        result["status"] = "FAIL"
        # Only keep the first meaningful line — strip Chrome crash dumps
        raw = str(e)
        first_line = next(
            (ln.strip() for ln in raw.splitlines() if ln.strip() and "symbol" not in ln.lower()),
            raw.splitlines()[0] if raw.splitlines() else "Unknown error"
        )
        result["message"] = first_line
        result["errorStack"] = traceback.format_exc()
    finally:
        products.screenshot_on_fail(result)
        result["duration"] = round(time.time() - start, 2)

    return result
