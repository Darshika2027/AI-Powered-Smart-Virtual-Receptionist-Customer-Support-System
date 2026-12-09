import os, csv, time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait

URL = "http://localhost:4300"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ui-test-results-final")
os.makedirs(OUT, exist_ok=True)

results = []
console_errors = []

def check(name, passed, details=""):
    status = "PASS" if passed else "FAIL"
    results.append([name, status, str(details)])
    print(f"[{status}] {name} {details}")

options = Options()
options.add_argument("--disable-notifications")
options.add_argument("--disable-extensions")
options.set_capability("goog:loggingPrefs", {"browser": "ALL"})

driver = None

try:
    print("\n===== VOXDESK FULL UI TESTING =====")
    driver = webdriver.Chrome(options=options)
    driver.set_page_load_timeout(40)
    wait = WebDriverWait(driver, 15)

    driver.get(URL)
    wait.until(lambda d: d.execute_script("return document.readyState") == "complete")
    time.sleep(3)

    print("\n===== 1. PAGE TESTING =====")
    check("Correct URL", driver.current_url.startswith(URL), driver.current_url)
    check("Page title exists", bool(driver.title), driver.title)

    body = driver.find_element(By.TAG_NAME, "body").text
    check("Page content visible", bool(body.strip()))
    check("VoxDesk branding", "VOXDESK" in body.upper())

    print("\n===== 2. FORM TESTING =====")
    inputs = [x for x in driver.find_elements(By.TAG_NAME, "input") if x.is_displayed()]
    buttons = [x for x in driver.find_elements(By.TAG_NAME, "button") if x.is_displayed()]

    check("Visible input fields", len(inputs) >= 2, f"Count={len(inputs)}")
    check("Visible buttons", len(buttons) >= 1, f"Count={len(buttons)}")

    password_inputs = [
        x for x in inputs
        if x.get_attribute("type") == "password"
    ]
    check("Password field exists", len(password_inputs) >= 1)

    email_inputs = [
        x for x in inputs
        if x.get_attribute("type") == "email"
    ]
    check("Email input exists", len(email_inputs) >= 1)

    print("\n===== 3. EMPTY FORM VALIDATION =====")
    if buttons:
        buttons[0].click()
        time.sleep(1)

        validation = driver.execute_script("""
            const invalid = [...document.querySelectorAll('input')]
                .filter(x => x.willValidate && !x.checkValidity());
            const messages = [...document.querySelectorAll(
                '[role="alert"], .error, .error-message, .invalid-feedback'
            )].filter(x => x.offsetParent !== null);
            return {
                invalidCount: invalid.length,
                messages: messages.map(x => x.innerText)
            };
        """)

        check("Empty form has browser validation or visible errors",
              validation["invalidCount"] > 0 or len(validation["messages"]) > 0,
              str(validation))
    else:
        check("Empty form validation", False, "No visible button")

    print("\n===== 4. RESPONSIVE TESTING =====")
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
                width: innerWidth,
                height: innerHeight,
                documentWidth: document.documentElement.scrollWidth,
                documentHeight: document.documentElement.scrollHeight
            };
        """)

        check(name + " viewport width", metrics["width"] == width, str(metrics))
        check(name + " no horizontal overflow",
              metrics["documentWidth"] <= width + 1, str(metrics))

        driver.save_screenshot(os.path.join(OUT, name + ".png"))

    driver.execute_cdp_cmd("Emulation.clearDeviceMetricsOverride", {})
    
    print("\n===== 5. BROWSER CONSOLE =====")
    for entry in driver.get_log("browser"):
        if entry["level"] == "SEVERE":
            console_errors.append(entry["message"])
    check("No severe browser console errors",
          len(console_errors) == 0, f"Count={len(console_errors)}")

except Exception as e:
    check("Test execution", False, f"{type(e).__name__}: {e}")

finally:
    if driver:
        driver.quit()

    report = os.path.join(OUT, "UI_Test_Report.csv")
    with open(report, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(["Test Case", "Status", "Details"])
        writer.writerows(results)

    with open(os.path.join(OUT, "Console_Errors.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(console_errors) if console_errors else "No severe console errors captured.")

    passed = sum(1 for r in results if r[1] == "PASS")
    failed = sum(1 for r in results if r[1] == "FAIL")

    print("\n===== FINAL UI TEST SUMMARY =====")
    print("TOTAL:", len(results))
    print("PASSED:", passed)
    print("FAILED:", failed)
    print("PASS RATE:", round(passed / len(results) * 100, 2) if results else 0, "%")
    print("REPORT:", report)
    print("SCREENSHOTS:", OUT)

    if failed:
        print("RESULT: REVIEW REQUIRED")
    else:
        print("RESULT: ALL EXECUTED CHECKS PASSED")
