"""
TC-SD-01: Standard user can log in successfully.
Expected: PASS — redirected to /inventory.html
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))

import time, traceback
from pages.login_page import LoginPage
from data.users import STANDARD_USER


def run(driver, job=None):
    result = {
        "testName": "[SauceDemo] TC-01: Standard User Login",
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
        page.login(STANDARD_USER["username"], STANDARD_USER["password"])

        if page.is_logged_in():
            result["status"] = "PASS"
            result["message"] = "Standard user logged in — inventory page reached."
        else:
            result["status"] = "FAIL"
            result["message"] = f"Login did not reach inventory. URL: {page.current_url}"

    except Exception as e:
        result["status"] = "FAIL"
        result["message"] = str(e)
        result["errorStack"] = traceback.format_exc()
    finally:
        page.screenshot_on_fail(result)
        result["duration"] = round(time.time() - start, 2)

    return result
