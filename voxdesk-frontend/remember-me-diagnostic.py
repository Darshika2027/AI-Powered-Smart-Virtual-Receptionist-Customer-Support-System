from selenium import webdriver
from selenium.webdriver.common.by import By
import time

options = webdriver.ChromeOptions()
options.add_argument("--headless=new")
options.add_argument("--no-sandbox")

driver = webdriver.Chrome(options=options)

try:
    driver.get("http://localhost:4300/")
    time.sleep(2)

    result = driver.execute_script("""
        const elements = [...document.querySelectorAll('body *')];

        return elements
          .filter(el => {
            const text = (el.innerText || '').trim().toLowerCase();
            return text === 'remember me';
          })
          .map(el => ({
            tag: el.tagName,
            html: el.outerHTML.slice(0, 2000),
            parent: el.parentElement ? el.parentElement.outerHTML.slice(0, 3000) : ''
          }));
    """)

    print("\\n========== REMEMBER ME HTML ==========")
    for item in result:
        print(item)

    print("\\n========== CHECKBOX ELEMENTS ==========")
    for el in driver.find_elements(By.CSS_SELECTOR, "input"):
        print({
            "type": el.get_attribute("type"),
            "name": el.get_attribute("name"),
            "checked": el.is_selected(),
            "visible": el.is_displayed()
        })

finally:
    driver.quit()
