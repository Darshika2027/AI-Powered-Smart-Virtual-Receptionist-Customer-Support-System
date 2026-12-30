from selenium import webdriver
import time

options = webdriver.ChromeOptions()
options.add_argument("--headless=new")
options.add_argument("--no-sandbox")
options.add_argument("--disable-dev-shm-usage")

driver = webdriver.Chrome(options=options)

try:
    for name, width, height in [
        ("Mobile", 390, 844),
        ("SmallMobile", 320, 720)
    ]:
        driver.execute_cdp_cmd("Emulation.setDeviceMetricsOverride", {
            "width": width,
            "height": height,
            "deviceScaleFactor": 1,
            "mobile": True
        })

        driver.get("http://localhost:4300/")
        time.sleep(2)

        result = driver.execute_script("""
            const vw = window.innerWidth;
            return {
                innerWidth: window.innerWidth,
                clientWidth: document.documentElement.clientWidth,
                pageWidth: document.documentElement.scrollWidth,
                overflow: document.documentElement.scrollWidth > vw + 2,
                waves: [...document.querySelectorAll('.particle-wave')].map(el => {
                    const r = el.getBoundingClientRect();
                    return {
                        class: el.className,
                        left: Math.round(r.left),
                        right: Math.round(r.right),
                        width: Math.round(r.width)
                    };
                })
            };
        """)

        print("\\n==========", name, "==========")
        print(result)

        driver.save_screenshot(
            f"{name}_accurate.png"
        )

finally:
    driver.quit()
