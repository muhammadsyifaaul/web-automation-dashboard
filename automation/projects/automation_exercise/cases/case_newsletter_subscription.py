"""
TC-AE-04: Newsletter subscription on home page shows success message.

The site has a known flaky behaviour: the subscription success alert sometimes
doesn't appear or is hidden behind an ad overlay. We detect and report this.

Expected: PASS — 'You have been successfully subscribed!' appears.
Bug condition: message absent or empty after submitting a valid email.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))

import time, traceback
from pages.home_page import HomePage
from data.users import NEWSLETTER_EMAIL

EXPECTED_MSG = "You have been successfully subscribed!"


def run(driver, job=None):
    result = {
        "testName": "[AutomationExercise] TC-04: Newsletter Subscription Success Message",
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
    try:
        home.open()

        # Scroll to footer where subscription form lives
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(1)

        msg = home.subscribe(NEWSLETTER_EMAIL)

        if EXPECTED_MSG in msg:
            result["status"] = "PASS"
            result["message"] = f"Subscription confirmed: '{msg}'"
        elif msg:
            result["status"] = "FAIL"
            result["message"] = (
                f"BUG DETECTED: Unexpected subscription message. "
                f"Expected: '{EXPECTED_MSG}' | Got: '{msg}'"
            )
        else:
            result["status"] = "FAIL"
            result["message"] = (
                "BUG DETECTED: No success message shown after newsletter subscription. "
                "The confirmation alert may be missing or hidden."
            )

    except Exception as e:
        result["status"] = "FAIL"
        result["message"] = str(e)
        result["errorStack"] = traceback.format_exc()
    finally:
        home.screenshot_on_fail(result)
        result["duration"] = round(time.time() - start, 2)

    return result
