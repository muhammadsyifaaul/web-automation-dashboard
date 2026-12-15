"""
Dispatcher for AutomationExercise.com project.

Test cases:
  run_invalid_login            TC-AE-01  Wrong credentials → error message check
  run_duplicate_email_signup   TC-AE-02  Duplicate email registration blocked (BUG detection)
  run_product_search           TC-AE-03  Search returns correct results
  run_newsletter_subscription  TC-AE-04  Newsletter form confirmation message

Bug cases targeted:
  - TC-AE-02: Existing email should be rejected with 'Email Address already exist!'
  - TC-AE-04: Newsletter success alert sometimes absent (flaky/missing UI feedback)
"""
import os, importlib.util, traceback

CASES_DIR = os.path.join(os.path.dirname(__file__), "cases")


def _run_case(driver, job, filename: str) -> dict:
    filepath = os.path.join(CASES_DIR, filename)
    try:
        name = os.path.splitext(filename)[0]
        spec = importlib.util.spec_from_file_location(name, filepath)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        if hasattr(mod, "run"):
            return mod.run(driver, job)
        raise AttributeError(f"No 'run' function in {filename}")
    except Exception as e:
        return {
            "testName": filename,
            "status": "FAIL",
            "message": str(e),
            "errorStack": traceback.format_exc(),
            "screenshotBase64": "",
            "duration": 0,
        }


def run_invalid_login(driver, job=None):
    return _run_case(driver, job, "case_invalid_login.py")


def run_duplicate_email_signup(driver, job=None):
    return _run_case(driver, job, "case_duplicate_email_signup.py")


def run_product_search(driver, job=None):
    return _run_case(driver, job, "case_product_search.py")


def run_newsletter_subscription(driver, job=None):
    return _run_case(driver, job, "case_newsletter_subscription.py")
