import os
import csv
import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

BASE_URL = "http://localhost:4300/"

OUTPUT = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "ui-test-responsive-retest-v2"
)

os.makedirs(OUTPUT, exist_ok=True)

viewports = [
    ("Desktop_1920x1080", 1920, 1080),
    ("Laptop_1366x768", 1366, 768),
    ("Tablet_768x1024", 768, 1024),
    ("Mobile_390x844", 390, 844),
    ("SmallMobile_320x720", 320, 720),
]

results = []

print("\n===== VOXDESK RESPONSIVE RETEST V2 =====")

for name, width, height in viewports:
    driver = None

    try:
        options = Options()
        options.add_argument("--headless=new")
        options.add_argument("--disable-gpu")
        options.add_argument("--disable-extensions")
        options.add_argument("--no-first-run")
        options.add_argument("--no-default-browser-check")
        options.add_argument("--force-device-scale-factor=1")

        driver = webdriver.Chrome(options=options)
        driver.set_page_load_timeout(30)

        # Set the actual webpage viewport using Chrome DevTools.
        driver.execute_cdp_cmd(
            "Emulation.setDeviceMetricsOverride",
            {
                "width": width,
                "height": height,
                "deviceScaleFactor": 1,
                "mobile": width <= 768
            }
        )

        driver.get(BASE_URL)
        time.sleep(2)

        metrics = driver.execute_script("""
            return {
                innerWidth: window.innerWidth,
                innerHeight: window.innerHeight,
                clientWidth: document.documentElement.clientWidth,
                clientHeight: document.documentElement.clientHeight,
                scrollWidth: document.documentElement.scrollWidth,
                scrollHeight: document.documentElement.scrollHeight
            };
        """)

        actual_width = metrics["innerWidth"]
        actual_height = metrics["innerHeight"]
        client_width = metrics["clientWidth"]
        document_width = metrics["scrollWidth"]

        width_correct = actual_width == width
        height_correct = actual_height == height
        no_overflow = document_width <= client_width

        passed = width_correct and height_correct and no_overflow

        screenshot = os.path.join(OUTPUT, name + ".png")
        driver.save_screenshot(screenshot)

        status = "PASS" if passed else "FAIL"

        results.append({
            "Test": name,
            "RequestedWidth": width,
            "ActualViewportWidth": actual_width,
            "RequestedHeight": height,
            "ActualViewportHeight": actual_height,
            "ClientWidth": client_width,
            "DocumentWidth": document_width,
            "WidthCorrect": width_correct,
            "HeightCorrect": height_correct,
            "NoHorizontalOverflow": no_overflow,
            "Status": status,
            "Error": ""
        })

        print("[{}] {}".format(status, name))
        print("  Requested:", width, "x", height)
        print("  Actual:", actual_width, "x", actual_height)
        print("  Client width:", client_width)
        print("  Document width:", document_width)
        print("  Width correct:", width_correct)
        print("  Height correct:", height_correct)
        print("  No horizontal overflow:", no_overflow)

    except Exception as error:
        results.append({
            "Test": name,
            "RequestedWidth": width,
            "ActualViewportWidth": "",
            "RequestedHeight": height,
            "ActualViewportHeight": "",
            "ClientWidth": "",
            "DocumentWidth": "",
            "WidthCorrect": "",
            "HeightCorrect": "",
            "NoHorizontalOverflow": "",
            "Status": "ERROR",
            "Error": str(error).splitlines()[0]
        })

        print("[ERROR] {} | {}".format(
            name, str(error).splitlines()[0]
        ))

    finally:
        if driver:
            try:
                driver.quit()
            except Exception:
                pass

report = os.path.join(OUTPUT, "Responsive_Retest_Report.csv")

fields = [
    "Test",
    "RequestedWidth",
    "ActualViewportWidth",
    "RequestedHeight",
    "ActualViewportHeight",
    "ClientWidth",
    "DocumentWidth",
    "WidthCorrect",
    "HeightCorrect",
    "NoHorizontalOverflow",
    "Status",
    "Error"
]

with open(report, "w", newline="", encoding="utf-8-sig") as file:
    writer = csv.DictWriter(file, fieldnames=fields)
    writer.writeheader()
    writer.writerows(results)

passed = sum(1 for item in results if item["Status"] == "PASS")
failed = sum(1 for item in results if item["Status"] == "FAIL")
errors = sum(1 for item in results if item["Status"] == "ERROR")

print("\n===== RESPONSIVE RETEST V2 SUMMARY =====")
print("Total:", len(results))
print("Passed:", passed)
print("Failed:", failed)
print("Errors:", errors)

print("Report:", report)
print("Screenshots:", OUTPUT)

if passed == len(viewports):
    print("RESULT: ALL RESPONSIVE CHECKS PASSED")
else:
    print("RESULT: REVIEW REQUIRED")
