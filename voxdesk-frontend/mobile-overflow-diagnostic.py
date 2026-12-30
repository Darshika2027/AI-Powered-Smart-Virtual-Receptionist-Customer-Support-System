from selenium import webdriver
from selenium.webdriver.common.by import By
import time

options = webdriver.ChromeOptions()
options.add_argument("--headless=new")
options.add_argument("--disable-gpu")
options.add_argument("--no-sandbox")
options.add_argument("--disable-dev-shm-usage")

driver = webdriver.Chrome(options=options)

try:
    for name, width, height in [
        ("Mobile", 390, 844),
        ("SmallMobile", 320, 720)
    ]:
        driver.set_window_size(width, height)
        driver.get("http://localhost:4300/")
        time.sleep(2)

        print(f"\n========== {name} {width}x{height} ==========")

        data = driver.execute_script("""
            const vw = document.documentElement.clientWidth;
            return {
                viewport: vw,
                scrollWidth: document.documentElement.scrollWidth,
                elements: [...document.querySelectorAll('body *')]
                    .map(el => {
                        const r = el.getBoundingClientRect();
                        const s = getComputedStyle(el);
                        return {
                            tag: el.tagName,
                            className: String(el.className).slice(0,100),
                            width: Math.round(r.width),
                            left: Math.round(r.left),
                            right: Math.round(r.right),
                            position: s.position,
                            overflow: s.overflowX
                        };
                    })
                    .filter(x => x.width > 0 && (x.right > vw + 2 || x.left < -2))
                    .sort((a,b) => b.right - a.right)
                    .slice(0,20)
            };
        """)

        print("Viewport:", data["viewport"])
        print("Page width:", data["scrollWidth"])
        print("Overflow elements:")

        for element in data["elements"]:
            print(element)

finally:
    driver.quit()
