import os
import re
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options

BASE_URL = "http://localhost:4200"
RESULTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ui-test-results-v2")
os.makedirs(RESULTS, exist_ok=True)

options = Options()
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
    print("\n===== STARTING SELENIUM V2 =====")
    driver = webdriver.Chrome(options=options)
    driver.set_page_load_timeout(30)
    driver.get(BASE_URL)
    time.sleep(3)

    print("\n===== PAGE INFORMATION =====")
    title = driver.title
    body_text = driver.find_element(By.TAG_NAME, "body").text
    normalized = re.sub(r"\s+", "", body_text).upper()

    print("Page title:", title)
    print("Visible text:", body_text[:1200].replace("\n", " | "))

    check("Application loaded", driver.current_url.startswith(BASE_URL))
    check("Page title is not empty", bool(title.strip()))
    check("VoxDesk branding found", "VOXDESK" in normalized)

    if "VOXDESK" not in normalized:
        print("[INFO] Inspect logo elements:")
        for element in driver.find_elements(By.CSS_SELECTOR, "a, header, h1, h2"):
            if element.is_displayed():
                print("  ", element.tag_name, repr(element.text))

    print("\n===== LOGIN ELEMENTS =====")
    visible_inputs = [
        x for x in driver.find_elements(By.TAG_NAME, "input")
        if x.is_displayed()
    ]
    visible_buttons = [
        x for x in driver.find_elements(By.TAG_NAME, "button")
        if x.is_displayed()
    ]

    check("Login inputs visible", len(visible_inputs) >= 2,
          f"Count: {len(visible_inputs)}")
    check("Buttons visible", len(visible_buttons) >= 1,
          f"Count: {len(visible_buttons)}")

    print("\n===== RESPONSIVE VIEWPORT TESTS =====")

    viewports = [
        ("Desktop_1920x1080", 1920, 1080, False),
        ("Laptop_1366x768", 1366, 768, False),
        ("Tablet_768x1024", 768, 1024, True),
        ("Mobile_390x844", 390, 844, True),
        ("SmallMobile_320x720", 320, 720, True)
    ]

    for name, width, height, mobile in viewports:
        driver.execute_cdp_cmd("Emulation.setDeviceMetricsOverride", {
            "width": width,
            "height": height,
            "deviceScaleFactor": 1,
            "mobile": mobile
        })

        time.sleep(1.5)

        metrics = driver.execute_script("""
            return {
                viewportWidth: window.innerWidth,
                viewportHeight: window.innerHeight,
                documentWidth: document.documentElement.scrollWidth,
                bodyWidth: document.body.scrollWidth,
                documentHeight: document.documentElement.scrollHeight
            };
        """)

        actual_width = metrics["viewportWidth"]
        actual_height = metrics["viewportHeight"]
        horizontal_overflow = metrics["documentWidth"] > actual_width + 1

        check(f"{name} viewport width",
              actual_width == width,
              f"Expected {width}, actual {actual_width}")

        check(f"{name} viewport height",
              actual_height == height,
              f"Expected {height}, actual {actual_height}")

        check(f"{name} no horizontal overflow",
              not horizontal_overflow,
              f"Document {metrics['documentWidth']}px / Viewport {actual_width}px")

        print("[INFO]", name, metrics)

        screenshot = os.path.join(RESULTS, name + ".png")
        driver.save_screenshot(screenshot)
        print("[SCREENSHOT]", screenshot)

    driver.execute_cdp_cmd("Emulation.clearDeviceMetricsOverride", {})

    print("\n===== FINAL SUMMARY =====")
    print("PASSED:", passed)
    print("FAILED:", failed)
    print("TOTAL:", passed + failed)

    if failed:
        print("RESULT: REVIEW REQUIRED")
    else:
        print("RESULT: ALL CHECKS PASSED")

except Exception as error:
    print("\n[ERROR]", type(error).__name__, str(error))
    failed += 1

finally:
    if driver:
        driver.quit()

    print("\n===== TEST FINISHED =====")
