"""
TC-AE-02: Registering with an already-existing email is correctly rejected.

This is TC-05 from the official AutomationExercise test cases.
The site should show 'Email Address already exist!' — if it does, the test
PASSES (validation works). If the message is missing or wrong, the test FAILS.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))

import time, traceback
from pages.home_page import HomePage
from pages.login_page import LoginPage
from data.users import EXISTING_EMAIL, SIGNUP_NAME

EXPECTED_ERROR = "Email Address already exist!"


def run(driver, job=None):
    result = {
        "testName": "[AutomationExercise] TC-02: Duplicate Email Signup Rejected",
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
        login.signup_enter_name_email(SIGNUP_NAME, EXISTING_EMAIL)

        error = login.signup_error()

        if EXPECTED_ERROR in error:
            # Site correctly blocked the duplicate — expected behaviour
            result["status"] = "PASS"
            result["message"] = (
                f"Duplicate email correctly rejected. "
                f"Error shown: '{error}'"
            )
        elif error:
            # Some other error message appeared — unexpected
            result["status"] = "FAIL"
            result["message"] = (
                f"Unexpected error message for duplicate email signup. "
                f"Expected: '{EXPECTED_ERROR}' — Got: '{error}'"
            )
        else:
            # No error at all — site allowed a duplicate registration
            result["status"] = "FAIL"
            result["message"] = (
                f"No error shown after submitting existing email '{EXISTING_EMAIL}'. "
                f"Site may have allowed re-registration. Current URL: {driver.current_url}"
            )

    except Exception as e:
        result["status"] = "FAIL"
        result["message"] = str(e)
        result["errorStack"] = traceback.format_exc()
    finally:
        login.screenshot_on_fail(result)
        result["duration"] = round(time.time() - start, 2)

    return result
