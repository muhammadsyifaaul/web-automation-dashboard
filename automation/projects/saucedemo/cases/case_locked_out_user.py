"""
TC-SD-02: Locked-out user cannot log in and sees the correct error message.

The site is expected to block this account. If the error message appears,
the access control is working — test PASSES.
If the user somehow gets through, that is the real failure.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))

import time, traceback
from pages.login_page import LoginPage
from data.users import LOCKED_OUT_USER

EXPECTED_ERROR = "Epic sadface: Sorry, this user has been locked out."


def run(driver, job=None):
    result = {
        "testName": "[SauceDemo] TC-02: Locked-Out User Cannot Login",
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
        page.login(LOCKED_OUT_USER["username"], LOCKED_OUT_USER["password"])

        error = page.error_message()

        if EXPECTED_ERROR in error:
            # Login correctly blocked with the right message
            result["status"] = "PASS"
            result["message"] = (
                f"Access correctly denied for locked_out_user. "
                f"Error shown: '{error}'"
            )
        elif page.is_logged_in():
            # Locked user got through — access control broken
            result["status"] = "FAIL"
            result["message"] = (
                "locked_out_user was able to log in — access control is not working."
            )
        else:
            result["status"] = "FAIL"
            result["message"] = (
                f"Unexpected state after login attempt. "
                f"Error shown: '{error}' — URL: {page.current_url}"
            )

    except Exception as e:
        result["status"] = "FAIL"
        result["message"] = str(e)
        result["errorStack"] = traceback.format_exc()
    finally:
        page.screenshot_on_fail(result)
        result["duration"] = round(time.time() - start, 2)

    return result
