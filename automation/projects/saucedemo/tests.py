"""
Dispatcher for SauceDemo project.

Test cases:
  run_standard_login          TC-01  Standard user login (should PASS)
  run_locked_out_user         TC-02  Locked-out user blocked (BUG — reports FAIL)
  run_problem_user_images     TC-03  Problem user broken images (BUG — reports FAIL)
  run_add_to_cart             TC-04  Standard user add to cart (should PASS)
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


def run_standard_login(driver, job=None):
    return _run_case(driver, job, "case_standard_login.py")


def run_locked_out_user(driver, job=None):
    return _run_case(driver, job, "case_locked_out_user.py")


def run_problem_user_images(driver, job=None):
    return _run_case(driver, job, "case_problem_user_images.py")


def run_add_to_cart(driver, job=None):
    return _run_case(driver, job, "case_add_to_cart.py")
