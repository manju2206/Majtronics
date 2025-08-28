from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
import time

options = Options()
driver = webdriver.Chrome(options=options)

driver.get("http://localhost:3000")
print("Opened browser at homepage")

driver.delete_all_cookies()
print("Deleted all cookies.")

try:
    logo = driver.find_element(By.XPATH, "//img[contains(@alt, 'logo')]")
    print("Logo found on homepage.")
except:
    print("Logo not found on homepage.")

try:
    driver.get("http://localhost:3000")
    search_input = driver.find_element(By.XPATH, "//input[@placeholder='Search products...']")
    search_input.send_keys("pho")
    time.sleep(2)
    suggestions = driver.find_elements(By.XPATH, "//div[contains(@class, 'absolute')]//div[contains(@class, 'cursor-pointer')]")
    if suggestions:
        print(f"Auto-suggestions enabled. Items displayed: {[s.text for s in suggestions]}")
    else:
        print("No auto-suggestions found (not implemented or no data).")
except Exception as e:
    print("Error during auto-suggestion check:", e)

try:
    driver.get("http://localhost:3000/register")  
    time.sleep(1)

    driver.find_element(By.NAME, "name").send_keys("Test")
    driver.find_element(By.NAME, "lastname").send_keys("User")
    driver.find_element(By.NAME, "email").send_keys("testuser@gmail.com")
    driver.find_element(By.NAME, "password").send_keys("Test@1234")
    driver.find_element(By.NAME, "confirmpassword").send_keys("Test@1234")
    driver.find_element(By.XPATH, "//button[contains(text(),'Sign up')]").click()
    print("User registration submitted.")
    time.sleep(2)
except Exception as e:
    print("User registration failed:", e)

try:
    driver.get("http://localhost:3000/login")
    time.sleep(1)
    
    driver.find_element(By.NAME, "email").send_keys("maya@gmail.com")
    driver.find_element(By.NAME, "password").send_keys("Maya@123")
    driver.find_element(By.XPATH, "//button[contains(text(),'Sign in')]").click()
    time.sleep(2)

    print("Session cookies after login:")
    for cookie in driver.get_cookies():
        print(cookie)
except Exception as e:
    print("Login not automated, skipping cookie check:", e)

try:
    driver.delete_all_cookies()
    driver.get("http://localhost:3000/login")
    time.sleep(2)

    email_input = driver.find_element(By.NAME, "email")
    password_input = driver.find_element(By.NAME, "password")
    
    email_input.clear()
    email_input.send_keys("wronguser@gmail.com")
    password_input.clear()
    password_input.send_keys("WrongPass123")

    driver.find_element(By.XPATH, "//button[contains(text(),'Sign in')]").click()
    time.sleep(2)

    error_element = driver.find_element(By.XPATH, "//*[contains(text(),'Invalid') or contains(text(),'incorrect')]")
    if error_element:
        print("Invalid login test passed: Error message displayed ->", error_element.text)
    else:
        print("Invalid login test failed: No error message found.")
except Exception as e:
    print("Error during invalid login test:", e)


try:
    driver.get("http://localhost:3000/shop")
    time.sleep(2)

    sorting_dropdown = driver.find_element(By.XPATH, "//select[@name='sort']")
    sorting_options = sorting_dropdown.find_elements(By.TAG_NAME, "option")
    print("Dropdown menu")
    for option in sorting_options:
        option.click()
        time.sleep(2) 
        print(f"Selected sorting option: {option.text}")

except Exception as e:
    print("Error during dropdown testing:", e)

print("\nClosing tab to check if session ends...")
driver.close()

driver2 = webdriver.Chrome(options=options)
driver2.get("http://localhost:3000")
print("Session cookies in new window:")
cookies = driver2.get_cookies()
print(cookies if cookies else "No session cookies - session ended")

driver2.set_window_size(1280, 800)
print("Set window size to 1280x800")

time.sleep(2)
driver2.quit()
