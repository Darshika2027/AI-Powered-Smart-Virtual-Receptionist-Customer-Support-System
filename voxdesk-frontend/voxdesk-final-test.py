import os
import csv
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

BASE_URL = "http://localhost:4300/"
RESULTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voxdesk-final-testing")
os.makedirs(RESULTS, exist_ok=True)

tests = []
errors = []

def check(name, passed, details=""):
    status = "PASS" if passed else "FAIL"
    tests.append({"Test": name, "Status": status, "Details": str(details)})
    print(f"[{status}] {name} | {details}")

options = webdriver.ChromeOptions()
options.add_argument("--headless=new")
options.add_argument("--disable-gpu")
options.add_argument("--no-sandbox")
options.add_argument("--disable-dev-shm-usage")
options.set_capability("goog:loggingPrefs", {"browser": "ALL"})

driver = None

try:
    driver = webdriver.Chrome(options=options)
    wait = WebDriverWait(driver, 15)

    # PAGE TESTING
    print("\n========== 1. PAGE TESTING ==========")
    driver.get(BASE_URL)
    wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
    wait.until(lambda d: d.execute_script("return document.readyState") == "complete")

    check("Page URL", "localhost:4300" in driver.current_url, driver.current_url)
    check("Page title", bool(driver.title.strip()), driver.title)

    body = driver.find_element(By.TAG_NAME, "body").text
    check("Page content", len(body.strip()) > 20, f"{len(body)} characters")
    check("VoxDesk branding", "voxdesk" in body.lower(), "Branding checked")

    # LOGIN FORM
    print("\n========== 2. LOGIN FORM TESTING ==========")
    forms = driver.find_elements(By.TAG_NAME, "form")
    check("Login form exists", len(forms) > 0, f"Forms: {len(forms)}")

    email_fields = driver.find_elements(
        By.CSS_SELECTOR, 'input[type="email"], input[name*="email" i]'
    )
    password_fields = driver.find_elements(
        By.CSS_SELECTOR, 'input[type="password"]'
    )

    email = next((x for x in email_fields if x.is_displayed()), None)
    password = next((x for x in password_fields if x.is_displayed()), None)

    check("Email input visible", email is not None, f"Found: {len(email_fields)}")
    check("Password input visible", password is not None, f"Found: {len(password_fields)}")

    visible_buttons = [
        b for b in driver.find_elements(By.TAG_NAME, "button") if b.is_displayed()
    ]
    check("Buttons visible", len(visible_buttons) >= 1, f"Count: {len(visible_buttons)}")

    # REQUIRED FIELD VALIDATION
    print("\n========== 3. FORM VALIDATION ==========")
    if forms:
        form = forms[0]
        validity = driver.execute_script(
            "return arguments[0].checkValidity()", form
        )
        check("Empty form required validation", not validity,
              "Empty fields should not be valid")

        if email:
            email.clear()
            email.send_keys("invalid-email")
            email_valid = driver.execute_script(
                "return arguments[0].checkValidity()", email
            )
            check("Invalid email format validation", not email_valid,
                  "Invalid email should be rejected")
            email.clear()

        if password:
            check("Password required attribute",
                  password.get_attribute("required") is not None,
                  f"required={password.get_attribute('required')}")

    # PASSWORD VISIBILITY TOGGLE
    print("\n========== 4. PASSWORD VISIBILITY ==========")
    if password:
        password_container = driver.execute_script("""
            let el = arguments[0];
            while (el && el !== document.body) {
                if (el.querySelectorAll('button').length > 0) return el;
                el = el.parentElement;
            }
            return null;
        """, password)

        toggle = None
        if password_container:
            candidates = password_container.find_elements(By.TAG_NAME, "button")
            if candidates:
                toggle = candidates[-1]

        if toggle:
            before = password.get_attribute("type")
            toggle.click()
            time.sleep(0.3)
            after = driver.execute_script(
                "return arguments[0].getAttribute('type')", password
            )
            check("Password visibility toggle", before != after,
                  f"{before} -> {after}")
            if before != after:
                toggle.click()
                time.sleep(0.2)
                restored = password.get_attribute("type") == before
                check("Password visibility restore", restored,
                      f"Restored: {password.get_attribute('type')}")
        else:
            check("Password visibility toggle", False,
                  "Could not locate toggle button")

    # REMEMBER ME
    print("\n========== 5. REMEMBER ME TESTING ==========")
    remember = driver.find_elements(By.CSS_SELECTOR, 'input[name="rememberMe"]')
    remember_label = driver.find_elements(By.CSS_SELECTOR, 'label.remember-option')

    if remember and remember_label:
        initial = remember[0].is_selected()

        remember_label[0].click()
        time.sleep(0.3)

        after_click = remember[0].is_selected()
        check("Remember Me checkbox interaction",
              after_click != initial,
              f"Initial={initial}, After click={after_click}")

        remember_label[0].click()
        time.sleep(0.3)

        restored = remember[0].is_selected() == initial
        check("Remember Me checkbox restore",
              restored,
              f"Restored={remember[0].is_selected()}")
    else:
        check("Remember Me checkbox interaction", False,
              "Remember Me input or label not found")

    # FORGOT PASSWORD - SAFE CHECK ONLY
    print("\n========== 6. FORGOT PASSWORD UI ==========")
    forgot = [
        b for b in driver.find_elements(By.TAG_NAME, "button")
        if b.is_displayed() and "forgot" in b.text.lower()
    ]
    forgot_links = [
        a for a in driver.find_elements(By.TAG_NAME, "a")
        if a.is_displayed() and "forgot" in a.text.lower()
    ]
    check("Forgot password control visible",
          len(forgot) + len(forgot_links) > 0,
          "Control checked; not clicked to avoid sending a reset email")

    # LOGIN SUBMIT CONTROL - DO NOT SEND REAL AUTH REQUEST
    print("\n========== 7. LOGIN SUBMIT UI ==========")
    submit = driver.find_elements(
        By.CSS_SELECTOR, 'button[type="submit"], input[type="submit"]'
    )
    check("Submit button exists", len(submit) > 0,
          f"Submit controls: {len(submit)}")

    # RESPONSIVE TESTING
    print("\n========== 8. RESPONSIVE TESTING ==========")
    viewports = [
        ("Desktop", 1920, 1080),
        ("Laptop", 1366, 768),
        ("Tablet", 768, 1024),
        ("Mobile", 390, 844),
        ("SmallMobile", 320, 720)
    ]

    for name, width, height in viewports:
        driver.execute_cdp_cmd("Emulation.setDeviceMetricsOverride", {
            "width": width,
            "height": height,
            "deviceScaleFactor": 1,
            "mobile": width <= 768
        })
        driver.get(BASE_URL)
        time.sleep(0.5)

        dimensions = driver.execute_script("""
            return {
                viewport: window.innerWidth,
                page: document.documentElement.scrollWidth,
                client: document.documentElement.clientWidth
            };
        """)

        correct_viewport = dimensions["viewport"] == width
        no_overflow = dimensions["page"] <= dimensions["client"] + 2

        check(f"{name} viewport", correct_viewport,
              f"Expected={width}, Actual={dimensions['viewport']}")
        check(f"{name} no horizontal overflow",
              correct_viewport and no_overflow,
              f"Page={dimensions['page']}, Client={dimensions['client']}")

        screenshot = os.path.join(RESULTS, f"{name}_Final.png")
        driver.save_screenshot(screenshot)
        check(f"{name} screenshot", os.path.exists(screenshot), screenshot)

    # BROWSER CONSOLE
    print("\n========== 9. BROWSER CONSOLE ==========")
    try:
        for entry in driver.get_log("browser"):
            if entry.get("level") == "SEVERE":
                errors.append(entry.get("message", ""))
        check("Browser severe console errors", len(errors) == 0,
              f"Count: {len(errors)}")
    except Exception as e:
        check("Browser console inspection", False, str(e))

except Exception as e:
    check("Test execution", False, repr(e))

finally:
    if driver:
        try:
            driver.quit()
        except Exception:
            pass

    report = os.path.join(RESULTS, "VoxDesk_Final_Test_Report.csv")
    with open(report, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=["Test", "Status", "Details"])
        writer.writeheader()
        writer.writerows(tests)

    with open(os.path.join(RESULTS, "Browser_Errors.txt"), "w",
              encoding="utf-8") as f:
        f.write("\n".join(errors) if errors else "No severe browser errors detected.")

    passed = sum(t["Status"] == "PASS" for t in tests)
    failed = sum(t["Status"] == "FAIL" for t in tests)
    total = len(tests)

    print("\n========== FINAL TEST SUMMARY ==========")
    print("TOTAL :", total)
    print("PASSED:", passed)
    print("FAILED:", failed)
    print("PASS RATE:", f"{passed / total * 100:.2f}%" if total else "0%")
    print("REPORT:", report)
    print("SCREENSHOTS:", RESULTS)
    print("========================================")

