import os
import csv
import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

BASE_URL = "http://localhost:4300/"
OUTPUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ui-test-responsive-retest")

os.makedirs(OUTPUT, exist_ok=True)

viewports = [
    ("Desktop_1920x1080", 1920, 1080),
    ("Laptop_1366x768", 1366, 768),
    ("Tablet_768x1024", 768, 1024),
    ("Mobile_390x844", 390, 844),
    ("SmallMobile_320x720", 320, 720),
]

results = []

print("\n===== VOXDESK RESPONSIVE RETEST =====")

for name, width, height in viewports:
    driver = None

    try:
        options = Options()
        options.add_argument("--headless=new")
        options.add_argument("--disable-gpu")
        options.add_argument("--disable-extensions")
        options.add_argument("--no-first-run")
        options.add_argument("--no-default-browser-check")
        options.add_argument("--window-size={},{}".format(width, height))

        driver = webdriver.Chrome(options=options)
        driver.set_page_load_timeout(30)
        driver.set_window_size(width, height)
        driver.get(BASE_URL)
        time.sleep(2)

        metrics = driver.execute_script("""
            return {
                viewportWidth: window.innerWidth,
                viewportHeight: window.innerHeight,
                documentWidth: document.documentElement.scrollWidth,
                documentHeight: document.documentElement.scrollHeight
            };
        """)

        actual_width = metrics["viewportWidth"]
        document_width = metrics["documentWidth"]

        no_overflow = document_width <= actual_width

        screenshot = os.path.join(OUTPUT, name + ".png")
        driver.save_screenshot(screenshot)

        results.append({
            "Test": name,
            "RequestedWidth": width,
            "ActualViewportWidth": actual_width,
            "ViewportHeight": metrics["viewportHeight"],
            "DocumentWidth": document_width,
            "NoHorizontalOverflow": no_overflow,
            "Status": "PASS" if no_overflow else "FAIL",
            "Error": ""
        })

        print("[{}] {} | {}".format(
            "PASS" if no_overflow else "FAIL",
            name,
            metrics
        ))

    except Exception as error:
        results.append({
            "Test": name,
            "RequestedWidth": width,
            "ActualViewportWidth": "",
            "ViewportHeight": "",
            "DocumentWidth": "",
            "NoHorizontalOverflow": "",
            "Status": "ERROR",
            "Error": str(error).splitlines()[0]
        })

        print("[ERROR] {} | {}".format(name, str(error).splitlines()[0]))

    finally:
        if driver:
            try:
                driver.quit()
            except Exception:
                pass

report = os.path.join(OUTPUT, "Responsive_Retest_Report.csv")

with open(report, "w", newline="", encoding="utf-8-sig") as file:
    writer = csv.DictWriter(file, fieldnames=[
        "Test",
        "RequestedWidth",
        "ActualViewportWidth",
        "ViewportHeight",
        "DocumentWidth",
        "NoHorizontalOverflow",
        "Status",
        "Error"
    ])
    writer.writeheader()
    writer.writerows(results)

passed = sum(1 for item in results if item["Status"] == "PASS")
failed = sum(1 for item in results if item["Status"] == "FAIL")
errors = sum(1 for item in results if item["Status"] == "ERROR")

print("\n===== RESPONSIVE RETEST SUMMARY =====")
print("Total:", len(results))
print("Passed:", passed)
print("Failed:", failed)
print("Errors:", errors)
print("Report:", report)
print("Screenshots:", OUTPUT)
