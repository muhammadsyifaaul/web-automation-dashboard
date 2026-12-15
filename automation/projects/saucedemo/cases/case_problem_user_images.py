"""
TC-SD-03: Problem user product images are all the same (broken display).

This is a known issue with the problem_user account on SauceDemo —
all product images share the same incorrect src instead of showing
unique images per product. The test verifies this broken state is
detectable by automation.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))

import time, traceback
from selenium.webdriver.common.by import By
from pages.login_page import LoginPage
from data.users import PROBLEM_USER


def run(driver, job=None):
    result = {
        "testName": "[SauceDemo] TC-03: Problem User — Product Images Display",
        "status": "FAIL",
        "message": "",
        "duration": 0,
        "screenshotBase64": "",
        "errorStack": "",
        "browser": driver.name,
        "environment": "local",
    }
    start = time.time()
    page = LoginPage(driver)
    try:
        page.open()
        page.login(PROBLEM_USER["username"], PROBLEM_USER["password"])

        if not page.is_logged_in():
            result["status"] = "FAIL"
            result["message"] = f"Login failed for problem_user. Error: '{page.error_message()}'"
        else:
            imgs = driver.find_elements(By.CSS_SELECTOR, ".inventory_item img")
            srcs = [img.get_attribute("src") for img in imgs]
            unique_srcs = set(srcs)

            if len(imgs) == 0:
                result["status"] = "FAIL"
                result["message"] = "No product images found on the inventory page."
            elif len(unique_srcs) == 1:
                # All images share the same src — this is the known broken state
                result["status"] = "FAIL"
                result["message"] = (
                    f"All {len(imgs)} product images share the same src — "
                    f"images are not displaying correctly for problem_user."
                )
            else:
                result["status"] = "PASS"
                result["message"] = (
                    f"Product images are displaying correctly "
                    f"({len(unique_srcs)} unique images across {len(imgs)} products)."
                )

    except Exception as e:
        result["status"] = "FAIL"
        result["message"] = str(e)
        result["errorStack"] = traceback.format_exc()
    finally:
        page.screenshot_on_fail(result)
        result["duration"] = round(time.time() - start, 2)

    return result
