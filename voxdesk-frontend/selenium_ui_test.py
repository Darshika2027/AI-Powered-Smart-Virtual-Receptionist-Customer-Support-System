import os
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options

BASE_URL = "http://localhost:4200"
RESULTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ui-test-results")
os.makedirs(RESULTS, exist_ok=True)

options = Options()
options.add_argument("--start-maximized")
options.add_argument("--disable-notifications")
options.add_argument("--disable-popup-blocking")

driver = None
passed = 0
failed = 0

def check(name, condition, detail=""):
    global passed, failed
    if condition:
        passed += 1
        print(f"[PASS] {name} {detail}")
    else:
        failed += 1
        print(f"[FAIL] {name} {detail}")

try:
    print("\n===== STARTING CHROME =====")
    driver = webdriver.Chrome(options=options)
    driver.set_page_load_timeout(30)
    driver.get(BASE_URL)
    time.sleep(3)

    # Page checks
    print("\n===== PAGE TESTS =====")
    check("Page loaded", driver.current_url.startswith(BASE_URL))
    check("Page title exists", bool(driver.title), f"Title: {driver.title}")

    body_text = driver.find_element(By.TAG_NAME, "body").text
    check("Page has visible content", len(body_text.strip()) > 0)

    check("VoxDesk branding visible", "VOXDESK" in body_text.upper())

    # Form checks
    print("\n===== LOGIN FORM TESTS =====")
    inputs = driver.find_elements(By.TAG_NAME, "input")
    buttons = driver.find_elements(By.TAG_NAME, "button")

    visible_inputs = [x for x in inputs if x.is_displayed()]
    visible_buttons = [x for x in buttons if x.is_displayed()]

    check("Visible input fields exist", len(visible_inputs) > 0,
          f"Count: {len(visible_inputs)}")
    check("Visible buttons exist", len(visible_buttons) > 0,
          f"Count: {len(visible_buttons)}")

    # Screen sizes
    print("\n===== RESPONSIVE TESTS =====")

    viewports = [
        ("Desktop_1920x1080", 1920, 1080),
        ("Laptop_1366x768", 1366, 768),
        ("Tablet_768x1024", 768, 1024),
        ("Mobile_390x844", 390, 844),
        ("SmallMobile_320x720", 320, 720)
    ]

    for name, width, height in viewports:
        driver.set_window_size(width, height)
        time.sleep(1)

        metrics = driver.execute_script("""
            return {
                width: window.innerWidth,
                height: window.innerHeight,
                bodyWidth: document.body.scrollWidth,
                documentWidth: document.documentElement.scrollWidth,
                bodyHeight: document.body.scrollHeight
            };
        """)

        overflow = metrics["documentWidth"] > metrics["width"] + 2

        check(f"{name} viewport applied",
              metrics["width"] == width,
              f"Actual: {metrics['width']}x{metrics['height']}")

        check(f"{name} no horizontal overflow",
              not overflow,
              f"Document width: {metrics['documentWidth']}, viewport: {width}")

        screenshot = os.path.join(RESULTS, name + ".png")
        driver.save_screenshot(screenshot)
        print(f"[SCREENSHOT] {screenshot}")

    # Final screenshot
    print("\n===== TEST SUMMARY =====")
    print(f"PASSED: {passed}")
    print(f"FAILED: {failed}")
    print(f"TOTAL:  {passed + failed}")

    if failed:
        print("RESULT: REVIEW REQUIRED")
    else:
        print("RESULT: ALL CHECKS PASSED")

except Exception as error:
    print(f"\n[ERROR] {type(error).__name__}: {error}")
    failed += 1

finally:
    if driver:
        driver.quit()

    print("\n===== SELENIUM TEST FINISHED =====")
