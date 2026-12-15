import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))

import time
import traceback
from pages.login_page import LoginPage
from data.credentials import VALID_USER


def run(driver, job=None):
    result = {
        "testName": "Valid Login (Practice Test Automation)",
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
        page.login(VALID_USER["username"], VALID_USER["password"])

        if page.is_logged_in():
            result["status"] = "PASS"
            result["message"] = "Login successful — heading confirmed."
        else:
            result["status"] = "FAIL"
            result["message"] = f"Login failed. Page source snippet: {driver.page_source[:300]}"

    except Exception as e:
        result["status"] = "FAIL"
        result["message"] = str(e)
        result["errorStack"] = traceback.format_exc()
    finally:
        page.screenshot_on_fail(result)
        result["duration"] = round(time.time() - start, 2)

    return result
