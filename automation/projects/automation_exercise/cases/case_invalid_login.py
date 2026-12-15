"""
TC-AE-01: Login with wrong credentials shows correct error message.

Expected: PASS — error 'Your email or password is incorrect!' appears.
This is TC-03 from the official AutomationExercise test cases.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))

import time, traceback
from pages.home_page import HomePage
from pages.login_page import LoginPage
from data.users import INVALID_USER

EXPECTED_ERROR = "Your email or password is incorrect!"


def run(driver, job=None):
    result = {
        "testName": "[AutomationExercise] TC-01: Invalid Login Error Message",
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
    login = LoginPage(driver)
    try:
        home.open()
        home.go_to_login()
        login.login(INVALID_USER["email"], INVALID_USER["password"])

        error = login.login_error()
        if EXPECTED_ERROR in error:
            result["status"] = "PASS"
            result["message"] = f"Correct error shown: '{error}'"
        elif error:
            # Bug: wrong/missing error message text
            result["status"] = "FAIL"
            result["message"] = (
                f"BUG DETECTED: Error message text mismatch. "
                f"Expected: '{EXPECTED_ERROR}' | Got: '{error}'"
            )
        else:
            result["status"] = "FAIL"
            result["message"] = (
                f"BUG DETECTED: No error message shown after invalid login. "
                f"Current URL: {driver.current_url}"
            )

    except Exception as e:
        result["status"] = "FAIL"
        result["message"] = str(e)
        result["errorStack"] = traceback.format_exc()
    finally:
        login.screenshot_on_fail(result)
        result["duration"] = round(time.time() - start, 2)

    return result
