import os
import time
import logging
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.common.exceptions import NoSuchElementException, WebDriverException, TimeoutException
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# Create screenshots directory if not exists
SCREENSHOT_DIR = "selenium_screenshots"
os.makedirs(SCREENSHOT_DIR, exist_ok=True)

def save_screenshot(driver, name):
    path = os.path.join(SCREENSHOT_DIR, f"{name}.png")
    driver.save_screenshot(path)
    logging.info(f"Screenshot saved: {path}")

def navigate_and_capture(driver, url, name):
    driver.get(url)
    logging.info(f"Opened {url}")
    time.sleep(2)
    save_screenshot(driver, name)

def click_element(driver, by, selector, description, screenshot_name):
    try:
        element = driver.find_element(by, selector)
        element.click()
        logging.info(f"Clicked {description}")
        time.sleep(2)
        save_screenshot(driver, screenshot_name)
        return True
    except NoSuchElementException:
        logging.warning(f"{description} not found, skipping")
        return False

def main():
    base_url = "http://localhost:3000"
    logging.info(f"Starting Selenium thorough test for {base_url}")

    # Setup Chrome options
    chrome_options = Options()
    chrome_options.add_argument("--headless")  # Run headless browser
    chrome_options.add_argument("--window-size=1920,1080")

    # Initialize WebDriver
    try:
        driver = webdriver.Chrome(service=ChromeService(ChromeDriverManager().install()), options=chrome_options)
    except WebDriverException as e:
        logging.error(f"Error initializing WebDriver: {e}")
        return

    test_passed = True

    try:
        # Homepage
        navigate_and_capture(driver, base_url, "01_homepage")

        # Register page
        navigate_and_capture(driver, f"{base_url}/register", "02_register_page")

        # Login page and perform login
        navigate_and_capture(driver, f"{base_url}/login", "03_login_page")
        try:
            email_input = driver.find_element(By.ID, "email")
            password_input = driver.find_element(By.ID, "password")
            login_button = driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
            email_input.clear()
            email_input.send_keys("admin@example.com")
            password_input.clear()
            password_input.send_keys("admin123")
            login_button.click()
            logging.info("Performed login with admin credentials")

            # Wait for an element that indicates successful login, e.g., logout button or user profile
            try:
                WebDriverWait(driver, 10).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, "a[href='/logout'], button.logout, .user-profile"))
                )
                logging.info("Login confirmed by presence of logout or user profile element")
                save_screenshot(driver, "04_after_login")
            except TimeoutException:
                logging.warning("Login confirmation element not found, login may have failed")
                save_screenshot(driver, "04_after_login_failed")
                test_passed = False

        except NoSuchElementException:
            logging.warning("Login form elements not found, skipping login step")
            test_passed = False

        # Shop page (after login)
        navigate_and_capture(driver, f"{base_url}/shop", "05_shop_page")

        # Click first product link on shop page (after login)
        try:
            product_links = driver.find_elements(By.CSS_SELECTOR, "a[href*='/product/']")
            if len(product_links) >= 1:
                product_links[0].click()  # zero-based index, first product
                logging.info("Clicked first product link")
                time.sleep(2)
                save_screenshot(driver, "06_product_page")
                # Add to cart button
                if not click_element(driver, By.CSS_SELECTOR, "button[data-testid='add-to-cart']", "Add to Cart button", "07_after_add_to_cart"):
                    test_passed = False
            else:
                logging.warning("No product links found, skipping product page test")
                test_passed = False
        except Exception as e:
            logging.warning(f"Error clicking first product link: {e}")
            test_passed = False

        # Wishlist page (requires login)
        navigate_and_capture(driver, f"{base_url}/wishlist", "08_wishlist_page")

        # Cart page (requires login)
        navigate_and_capture(driver, f"{base_url}/cart", "09_cart_page")

        # Checkout page (requires login)
        navigate_and_capture(driver, f"{base_url}/checkout", "10_checkout_page")

        # Search page
        navigate_and_capture(driver, f"{base_url}/search", "11_search_page")

        # Dashboard page (assuming /admin)
        navigate_and_capture(driver, f"{base_url}/admin", "12_admin_page")

    except Exception as e:
        logging.error(f"Error during thorough test execution: {e}")
        test_passed = False
    finally:
        driver.quit()
        logging.info("Selenium thorough test completed and browser closed")

    if test_passed:
        print("Selenium testing PASSED successfully.")
    else:
        print("Selenium testing FAILED. Please check logs and screenshots for details.")

if __name__ == "__main__":
    main()
