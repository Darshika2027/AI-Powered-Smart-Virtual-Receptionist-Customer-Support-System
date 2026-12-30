import os
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options

url = "http://localhost:4300"
output = os.path.join(os.path.dirname(__file__), "ui-test-results-v3")
os.makedirs(output, exist_ok=True)

options = Options()
options.add_argument("--window-size=1366,900")
options.add_argument("--disable-notifications")
options.add_argument("--disable-extensions")

driver = None

try:
    print("\n===== VOXDESK CORRECT URL TEST =====")

    driver = webdriver.Chrome(options=options)
    driver.set_page_load_timeout(40)
    driver.get(url)

    time.sleep(5)

    print("\nURL:", driver.current_url)
    print("TITLE:", driver.title)

    body = driver.find_element(By.TAG_NAME, "body").text
    print("\n===== RENDERED PAGE TEXT =====")
    print(body[:3000])

    print("\n===== UI CHECKS =====")

    checks = {
        "Page loaded": driver.current_url.startswith(url),
        "Page has visible content": len(body.strip()) > 0,
        "VoxDesk branding": "VOXDESK" in body.upper(),
        "Login inputs": len([
            x for x in driver.find_elements(By.TAG_NAME, "input")
            if x.is_displayed()
        ]) > 0,
        "Visible buttons": len([
            x for x in driver.find_elements(By.TAG_NAME, "button")
            if x.is_displayed()
        ]) > 0
    }

    for name, result in checks.items():
        print(f"[{'PASS' if result else 'FAIL'}] {name}")

    metrics = driver.execute_script("""
        return {
            width: window.innerWidth,
            height: window.innerHeight,
            documentWidth: document.documentElement.scrollWidth,
            documentHeight: document.documentElement.scrollHeight
        };
    """)

    print("\n===== DESKTOP VIEWPORT =====")
    print(metrics)

    screenshot = os.path.join(output, "VoxDesk_Desktop.png")
    driver.save_screenshot(screenshot)
    print("\nSCREENSHOT:", screenshot)

    print("\n===== BROWSER CONSOLE ERRORS =====")
    try:
        for entry in driver.get_log("browser"):
            if entry["level"] == "SEVERE":
                print(entry["message"])
    except Exception as error:
        print("Console log unavailable:", error)

except Exception as error:
    print("\nTEST ERROR:", type(error).__name__, str(error))

finally:
    if driver:
        driver.quit()

print("\n===== TEST COMPLETED =====")
