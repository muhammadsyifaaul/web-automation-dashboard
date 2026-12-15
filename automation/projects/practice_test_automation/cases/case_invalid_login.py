import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))

import time
import traceback
from pages.login_page import LoginPage
from data.credentials import INVALID_USER


def run(driver, job=None):
    result = {
        "testName": "Invalid Login Shows Error (Practice Test Automation)",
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
        page.login(INVALID_USER["username"], INVALID_USER["password"])

        error = page.error_message()
        if error and "Your password is invalid!" in error:
            result["status"] = "PASS"
            result["message"] = f"Correct error shown: '{error}'"
        else:
            result["status"] = "FAIL"
            result["message"] = f"Expected error message not found. Got: '{error}'"

    except Exception as e:
        result["status"] = "FAIL"
        result["message"] = str(e)
        result["errorStack"] = traceback.format_exc()
    finally:
        page.screenshot_on_fail(result)
        result["duration"] = round(time.time() - start, 2)

    return result
