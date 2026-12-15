"""
TC-SD-04: Standard user can add an item to the cart.
Expected: PASS — cart badge shows 1 after clicking Add to Cart.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))

import time, traceback
from pages.login_page import LoginPage
from pages.inventory_page import InventoryPage
from pages.cart_page import CartPage
from data.users import STANDARD_USER


def run(driver, job=None):
    result = {
        "testName": "[SauceDemo] TC-04: Standard User Add Item to Cart",
        "status": "FAIL",
        "message": "",
        "duration": 0,
        "screenshotBase64": "",
        "errorStack": "",
        "browser": driver.name,
        "environment": "local",
    }
    start = time.time()
    login = LoginPage(driver)
    inventory = InventoryPage(driver)
    cart = CartPage(driver)
    try:
        # Login
        login.open()
        login.login(STANDARD_USER["username"], STANDARD_USER["password"])

        if not login.is_logged_in():
            result["status"] = "FAIL"
            result["message"] = "Pre-condition failed: could not log in as standard_user."
        else:
            # Verify inventory loaded
            count = inventory.item_count()
            if count == 0:
                result["status"] = "FAIL"
                result["message"] = "No inventory items found on page."
            else:
                # Add first item
                inventory.add_first_item_to_cart()
                badge = inventory.cart_badge_count()

                if badge == 1:
                    result["status"] = "PASS"
                    result["message"] = f"Item added successfully. Cart badge shows {badge}."
                else:
                    result["status"] = "FAIL"
                    result["message"] = f"Cart badge expected 1, got {badge}."

    except Exception as e:
        result["status"] = "FAIL"
        result["message"] = str(e)
        result["errorStack"] = traceback.format_exc()
    finally:
        inventory.screenshot_on_fail(result)
        result["duration"] = round(time.time() - start, 2)

    return result
