import os
import sys
import time
import re
import inspect
import requests
import atexit
import signal
import traceback
import importlib.util
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from dotenv import load_dotenv

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------
load_dotenv()

BACKEND_URL    = os.getenv("BACKEND_URL", "http://localhost:3000/api")
POLL_INTERVAL  = 10  # seconds
DRIVER_INSTANCE = None

# ---------------------------------------------------------------------------
# Error message cleaner
# ---------------------------------------------------------------------------

_NOISE_PATTERNS = [
    r"Symbols not available.*",
    r"\(No symbol\).*",
    r"0x[0-9a-fA-F]{8,}",       # raw memory addresses
    r"Stacktrace:\s*",
    r"#\d+\s+0x[0-9a-fA-F]+.*", # numbered stack frames
    r"^\s*$",                    # blank lines
]
_NOISE_RE = re.compile("|".join(_NOISE_PATTERNS), re.MULTILINE)


def clean_error_message(msg: str) -> str:
    """Strip Chrome crash dump noise, return only the first readable line."""
    if not msg:
        return msg
    cleaned = _NOISE_RE.sub("", msg).strip()
    lines = [l.strip() for l in cleaned.splitlines() if l.strip()]
    if not lines:
        raw_lines = [l.strip() for l in msg.splitlines() if l.strip()]
        return raw_lines[0] if raw_lines else "An unknown error occurred."
    return lines[0]


def clean_result(result: dict) -> dict:
    """Sanitise message and errorStack before uploading to the backend."""
    if result.get("message"):
        result["message"] = clean_error_message(result["message"])
    if result.get("errorStack"):
        stack = result["errorStack"]
        stack = re.sub(r"Symbols not available\..*?(?=\n\w|\Z)", "", stack, flags=re.DOTALL)
        result["errorStack"] = stack.strip()
    return result


# ---------------------------------------------------------------------------
# Ad / tracker blocking via Chrome DevTools Protocol (CDP)
# ---------------------------------------------------------------------------

_AD_BLOCK_PATTERNS = [
    # Generic ad networks
    "*googlesyndication.com*",
    "*doubleclick.net*",
    "*googleadservices.com*",
    "*google-analytics.com*",
    "*googletagmanager.com*",
    "*googletagservices.com*",
    "*adsafeprotected.com*",
    "*moatads.com*",
    "*amazon-adsystem.com*",
    "*media.net*",
    "*outbrain.com*",
    "*taboola.com*",
    "*revcontent.com*",
    "*mgid.com*",
    "*bidvertiser.com*",
    "*popads.net*",
    "*popcash.net*",
    "*trafficjunky.net*",
    "*juicyads.com*",
    "*exoclick.com*",
    "*adsterra.com*",
    "*propellerads.com*",
    "*coinzilla.io*",
    "*a-ads.com*",
    # Trackers / analytics
    "*facebook.com/tr*",
    "*hotjar.com*",
    "*clarity.ms*",
    "*mixpanel.com*",
    "*segment.io*",
    # automationexercise.com specific ad domains
    "*ads.fusionadsnow.com*",
    "*cdn.fuseplatform.net*",
    "*a.realsrv.com*",
    "*realsrv.com*",
    "*vads.gunggo.com*",
    "*vads.trafficjunky.net*",
    "*dt00.net*",
    "*clickfuse.com*",
    "*mediaplex.com*",
    "*serving-sys.com*",
    "*nexac.com*",
    "*zedo.com*",
    "*mads.amazon-adsystem.com*",
    # Generic popup / redirect scripts
    "*popunder*",
    "*popup*tracker*",
    "*push-notification*",
    "*push_notification*",
]


def _apply_ad_block(driver) -> None:
    """
    Register ad/tracker URL patterns via CDP so Chrome blocks them before
    any navigation. Requests matching any pattern fail with
    net::ERR_BLOCKED_BY_CLIENT — the page renders without them.
    Non-fatal: if CDP call fails, tests still run unblocked.
    """
    try:
        driver.execute_cdp_cmd("Network.enable", {})
        driver.execute_cdp_cmd("Network.setBlockedURLs", {"urls": _AD_BLOCK_PATTERNS})
        print(f"[AdBlock] OK - Blocking {len(_AD_BLOCK_PATTERNS)} ad/tracker patterns via CDP.")
    except Exception as e:
        print(f"[AdBlock] WARNING - Could not apply CDP ad block: {e}")


# ---------------------------------------------------------------------------
# Driver lifecycle
# ---------------------------------------------------------------------------

def cleanup_driver():
    global DRIVER_INSTANCE
    if DRIVER_INSTANCE:
        print("Closing driver via cleanup...")
        try:
            DRIVER_INSTANCE.quit()
        except Exception as e:
            print(f"Error closing driver: {e}")
        finally:
            DRIVER_INSTANCE = None


def signal_handler(sig, frame):
    print(f"Received signal {sig}. Cleaning up...")
    cleanup_driver()
    sys.exit(0)


atexit.register(cleanup_driver)
signal.signal(signal.SIGTERM, signal_handler)
signal.signal(signal.SIGINT, signal_handler)


# ---------------------------------------------------------------------------
# Backend helpers
# ---------------------------------------------------------------------------

def get_next_job():
    try:
        resp = requests.get(f"{BACKEND_URL}/jobs/next")
        if resp.status_code == 200:
            data = resp.json()
            if data.get('success') and data.get('data'):
                return data['data']
        elif resp.status_code == 204:
            return None
    except Exception as e:
        print(f"Error polling backend: {e}")
    return None


def update_job_status(job_id, status):
    try:
        requests.post(f"{BACKEND_URL}/jobs/update-status", json={"id": job_id, "status": status})
    except Exception as e:
        print(f"Error updating job status: {e}")


def get_project_details(project_id):
    if not project_id:
        return None
    try:
        resp = requests.get(f"{BACKEND_URL}/projects/{project_id}")
        if resp.status_code == 200:
            data = resp.json()
            if data.get('success'):
                return data['data']
    except Exception as e:
        print(f"Error fetching project details: {e}")
    return None


def sanitize_project_name(name):
    return name.lower().replace(" ", "_").replace("-", "_")


def load_project_module(project_slug):
    project_path = os.path.join(os.path.dirname(__file__), "projects", project_slug, "tests.py")
    if not os.path.exists(project_path):
        print(f"No test script found at {project_path}")
        return None

    spec   = importlib.util.spec_from_file_location(f"projects.{project_slug}.tests", project_path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


# ---------------------------------------------------------------------------
# Job runner
# ---------------------------------------------------------------------------

def run_job(job):
    global DRIVER_INSTANCE

    print(f"Processing Job {job['id']}...")
    print(f"DEBUG JOB CONTENT: {job}")

    # 1. Identify project
    project_id = job.get('projectId')
    if not project_id:
        print("Job has no Project ID. Cannot execute.")
        update_job_status(job['id'], "Failed")
        return

    project = get_project_details(project_id)
    if not project:
        print(f"Project {project_id} not found.")
        update_job_status(job['id'], "Failed")
        return

    project_slug = sanitize_project_name(project['name'])
    if project.get('directory'):
        project_slug = project['directory']

    print(f"Project: {project['name']} -> Slug: {project_slug}")

    if project.get('baseUrl'):
        print(f"Setting TARGET_URL = {project['baseUrl']}")
        os.environ["TARGET_URL"] = project['baseUrl']

    # 2. Load test module
    module = load_project_module(project_slug)
    if not module:
        print(f"Could not load test module for {project_slug}. Looking for fallbacks...")
        fallback_slug = None
        if "ams4u" in project_slug:
            fallback_slug = "ams4u_cms_auto"
        elif "demo" in project_slug:
            fallback_slug = "demo_e_commerce"

        if fallback_slug:
            print(f"Trying fallback slug: '{fallback_slug}'")
            module = load_project_module(fallback_slug)
            if module:
                print(f"Fallback successful: Using '{fallback_slug}'")

    if not module:
        update_job_status(job['id'], "Failed")
        return

    # 3. Initialize driver (once per worker process)
    if not DRIVER_INSTANCE:
        try:
            options = Options()
            options.add_argument("--no-sandbox")
            options.add_argument("--disable-dev-shm-usage")
            options.add_argument("--disable-popup-blocking")
            options.add_argument("--disable-notifications")
            options.add_experimental_option("excludeSwitches", ["enable-logging"])
            # options.add_argument("--headless")  # uncomment for headless mode
            DRIVER_INSTANCE = webdriver.Chrome(options=options)
            _apply_ad_block(DRIVER_INSTANCE)
        except Exception as e:
            print(f"Failed to start driver: {e}")
            update_job_status(job['id'], "Failed")
            return

    # 4. Execute tests
    all_passed = True
    test_functions = [
        func for name, func in vars(module).items()
        if callable(func) and name.startswith("run_")
    ]

    test_filter = job.get('testFilter')
    if test_filter:
        print(f"Filter requested: {test_filter}")
        exact = [t for t in test_functions if t.__name__ == test_filter]
        filtered_functions = exact if exact else test_functions
        if not exact:
            print(f"Filter '{test_filter}' not found as a function name. Running all.")
    else:
        filtered_functions = test_functions

    if not filtered_functions:
        print("No 'run_*' functions found in test script.")
        update_job_status(job['id'], "Failed")
        return

    for test_func in filtered_functions:
        test_name = test_func.__name__
        print(f" Running {test_name}...")
        try:
            sig = inspect.signature(test_func)
            if len(sig.parameters) >= 2:
                result = test_func(DRIVER_INSTANCE, job)
            else:
                result = test_func(DRIVER_INSTANCE)

            result['projectId'] = project_id
            result = clean_result(result)

            print(f"  Result: {result['status']}. Uploading...")
            requests.post(f"{BACKEND_URL}/save-result", json=result)

            if result['status'] != "PASS":
                all_passed = False

        except Exception as e:
            print(f"  Error running {test_name}: {e}")
            traceback.print_exc()
            all_passed = False

    final_status = "Completed" if all_passed else "Failed"
    print(f"Job Finished: {final_status}")
    update_job_status(job['id'], final_status)
    print("---------------------------------------------------------------")
    cleanup_driver()


# ---------------------------------------------------------------------------
# Main loop
# ---------------------------------------------------------------------------

def main():
    print(f"Starting Multi-Project Automation Worker.")
    print(f"Backend: {BACKEND_URL}")

    print("----------------------------------------------------------------")
    print("  Auto-clearing pending jobs to prevent backlog execution...")
    try:
        requests.delete(f"{BACKEND_URL}/jobs/queue")
        print("  Queue cleared successfully.")
    except Exception as e:
        print(f"  Warning: Failed to clear queue: {e}")
    print("----------------------------------------------------------------")

    print(f"Polling every {POLL_INTERVAL}s...")

    while True:
        try:
            try:
                requests.post(f"{BACKEND_URL}/worker-heartbeat", timeout=2)
            except Exception:
                pass

            job = get_next_job()
            if job:
                run_job(job)
            else:
                print(f"[{time.strftime('%H:%M:%S')}] No pending jobs. Waiting...", end='\r')

        except Exception as e:
            print(f"Main loop error: {e}")
            traceback.print_exc()

        time.sleep(POLL_INTERVAL)


if __name__ == "__main__":
    main()
