import os
import csv
import time
from datetime import datetime

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import WebDriverException

BASE_URL = "http://localhost:4300/"
RESULTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ui-test-results-final")
os.makedirs(RESULTS, exist_ok=True)

REPORT = os.path.join(RESULTS, "UI_Test_Report.csv")
ERROR_FILE = os.path.join(RESULTS, "Console_Errors.txt")

results = []
console_errors = []

def record(name, status, details=""):
    results.append({
        "Test": name,
        "Status": status,
        "Details": str(details)
    })
    color = "\033[92m" if status == "PASS" else "\033[91m"
    print(f"{color}[{status}]\033[0m {name} | {details}")

options = webdriver.ChromeOptions()
options.add_argument("--headless=new")
options.add_argument("--disable-gpu")
options.add_argument("--no-sandbox")
options.add_argument("--disable-dev-shm-usage")
options.add_argument("--window-size=1920,1080")
options.add_argument("--disable-notifications")
options.set_capability("goog:loggingPrefs", {"browser": "ALL"})

driver = None

try:
    driver = webdriver.Chrome(options=options)
    wait = WebDriverWait(driver, 15)

    print("\n========== 1. PAGE TESTING ==========")
    driver.get(BASE_URL)
    wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
    wait.until(lambda d: d.execute_script("return document.readyState") == "complete")

    record("Frontend URL", "PASS" if "localhost:4300" in driver.current_url else "FAIL", driver.current_url)

    title = driver.title
    record("Page title", "PASS" if bool(title.strip()) else "FAIL", title)

    body_text = driver.find_element(By.TAG_NAME, "body").text
    record("Page content visible", "PASS" if len(body_text.strip()) > 20 else "FAIL",
           f"{len(body_text)} characters")

    record("VoxDesk branding", "PASS" if "VoxDesk".lower() in body_text.lower() else "FAIL",
           "Branding text checked")

    print("\n========== 2. LOGIN FORM TESTING ==========")

    inputs = driver.find_elements(By.CSS_SELECTOR, "input")
    visible_inputs = [x for x in inputs if x.is_displayed()]
    record("Visible input fields", "PASS" if len(visible_inputs) >= 2 else "FAIL",
           f"Count: {len(visible_inputs)}")

    email_fields = driver.find_elements(
        By.CSS_SELECTOR, 'input[type="email"], input[name*="email" i]'
    )
    record("Email field", "PASS" if any(x.is_displayed() for x in email_fields) else "FAIL",
           f"Found: {len(email_fields)}")

    password_fields = driver.find_elements(
        By.CSS_SELECTOR, 'input[type="password"]'
    )
    record("Password field", "PASS" if any(x.is_displayed() for x in password_fields) else "FAIL",
           f"Found: {len(password_fields)}")

    buttons = [b for b in driver.find_elements(By.TAG_NAME, "button") if b.is_displayed()]
    record("Visible buttons", "PASS" if len(buttons) >= 1 else "FAIL",
           f"Count: {len(buttons)}")

    form = driver.find_elements(By.TAG_NAME, "form")
    record("Login form exists", "PASS" if len(form) > 0 else "FAIL",
           f"Forms: {len(form)}")

    print("\n========== 3. EMPTY FORM VALIDATION ==========")

    validation_pass = False
    validation_details = "No validation result detected"

    if form:
        form_element = form[0]
        validity = driver.execute_script(
            "return arguments[0].checkValidity();", form_element
        )

        if not validity:
            validation_pass = True
            validation_details = "Browser required-field validation detected"
        else:
            submit_buttons = form_element.find_elements(
                By.CSS_SELECTOR, 'button[type="submit"], input[type="submit"]'
            )
            if not submit_buttons:
                submit_buttons = [
                    b for b in form_element.find_elements(By.TAG_NAME, "button")
                    if b.is_displayed()
                ]

            if submit_buttons:
                submit_buttons[0].click()
                time.sleep(1)
                message = driver.find_elements(
                    By.CSS_SELECTOR, ".login-message, .error, [role='alert']"
                )
                validation_pass = (
                    any(x.is_displayed() and x.text.strip() for x in message)
                    or not driver.execute_script(
                        "return arguments[0].checkValidity();", form_element
                    )
                )
                validation_details = "Submit interaction checked"

    record("Empty form validation", "PASS" if validation_pass else "REVIEW",
           validation_details)

    print("\n========== 4. RESPONSIVE TESTING ==========")

    viewports = [
        ("Desktop", 1920, 1080),
        ("Laptop", 1366, 768),
        ("Tablet", 768, 1024),
        ("Mobile", 390, 844),
        ("SmallMobile", 320, 720)
    ]

    for name, width, height in viewports:
        try:
            driver.set_window_size(width, height)
            time.sleep(0.7)

            dimensions = driver.execute_script("""
                return {
                    viewport: window.innerWidth,
                    page: document.documentElement.scrollWidth,
                    height: document.documentElement.scrollHeight
                };
            """)

            overflow = dimensions["page"] > dimensions["viewport"] + 2
            record(
                f"{name} layout",
                "PASS" if not overflow else "FAIL",
                f"Viewport={width}x{height}, PageWidth={dimensions['page']}"
            )

            screenshot = os.path.join(RESULTS, f"{name}.png")
            driver.save_screenshot(screenshot)
            record(f"{name} screenshot", "PASS" if os.path.exists(screenshot) else "FAIL",
                   screenshot)

        except WebDriverException as error:
            record(f"{name} responsive test", "FAIL", str(error).splitlines()[0])

    print("\n========== 5. BROWSER CONSOLE TESTING ==========")

    try:
        logs = driver.get_log("browser")
        for entry in logs:
            if entry.get("level") == "SEVERE":
                console_errors.append(entry.get("message", ""))

        record("Browser severe console errors",
               "PASS" if len(console_errors) == 0 else "FAIL",
               f"Count: {len(console_errors)}")
    except Exception as error:
        record("Browser console inspection", "REVIEW", str(error))

except Exception as error:
    record("Overall test execution", "FAIL", repr(error))

finally:
    if driver is not None:
        try:
            driver.quit()
        except Exception:
            pass

    with open(REPORT, "w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=["Test", "Status", "Details"])
        writer.writeheader()
        writer.writerows(results)

    with open(ERROR_FILE, "w", encoding="utf-8") as file:
        file.write("\n".join(console_errors) if console_errors else "No severe browser console errors detected.")

    passed = sum(1 for x in results if x["Status"] == "PASS")
    failed = sum(1 for x in results if x["Status"] == "FAIL")
    review = sum(1 for x in results if x["Status"] == "REVIEW")
    total = len(results)

    print("\n========== FINAL UI TEST SUMMARY ==========")
    print(f"TOTAL TESTS : {total}")
    print(f"PASSED      : {passed}")
    print(f"FAILED      : {failed}")
    print(f"REVIEW      : {review}")
    print(f"PASS RATE   : {(passed / total * 100):.2f}%" if total else "PASS RATE: 0%")
    print(f"\nREPORT: {REPORT}")
    print(f"SCREENSHOTS: {RESULTS}")
    print(f"CONSOLE ERRORS: {ERROR_FILE}")

    print("\n========== TESTING COMPLETED ==========")
