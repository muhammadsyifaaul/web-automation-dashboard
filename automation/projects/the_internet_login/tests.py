"""
Dispatcher for The-Internet Login project.
"""
import sys, os, importlib.util, traceback

CASES_DIR = os.path.join(os.path.dirname(__file__), "cases")


def _run_case_file(driver, job, filepath: str) -> dict:
    try:
        name = os.path.splitext(os.path.basename(filepath))[0]
        spec = importlib.util.spec_from_file_location(name, filepath)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        if hasattr(mod, "run"):
            return mod.run(driver, job)
        raise AttributeError(f"No 'run' function in {filepath}")
    except Exception as e:
        return {
            "testName": os.path.basename(filepath),
            "status": "FAIL",
            "message": str(e),
            "errorStack": traceback.format_exc(),
            "screenshotBase64": "",
            "duration": 0,
        }


def run_valid_login(driver, job=None):
    return _run_case_file(driver, job, os.path.join(CASES_DIR, "case_valid_login.py"))


def run_invalid_login(driver, job=None):
    return _run_case_file(driver, job, os.path.join(CASES_DIR, "case_invalid_login.py"))
