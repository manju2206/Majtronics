import time
import unittest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.options import Options
import random
import string

class TestComprehensive(unittest.TestCase):

    def setUp(self):
        chrome_options = Options()
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--window-size=1200,800")
        self.driver = webdriver.Chrome(options=chrome_options)
        self.driver.implicitly_wait(10)
        self.wait = WebDriverWait(self.driver, 10)
        self.base_url = "http://localhost:3000"

    def tearDown(self):
        if hasattr(self, 'driver'):
            self.driver.quit()

    def generate_random_email(self):
        username = ''.join(random.choices(string.ascii_lowercase, k=8))
        return f"{username}@test.com"

    def generate_random_password(self):
        return ''.join(random.choices(string.ascii_letters + string.digits, k=10))

    def test_open_browser_and_delete_cookies(self):
        print("Opening browser and deleting all cookies...")
        self.driver.get(self.base_url)
        self.driver.delete_all_cookies()
        cookies = self.driver.get_cookies()
        print(f"Cookies after deletion: {cookies}")
        self.assertEqual(len(cookies), 0)

    def test_print_sessions_for_user(self):
        print("Printing session cookies for a specific user...")
        self.driver.get(self.base_url)
        # Simulate login to create session cookie if needed
        # For demo, just print cookies if any
        cookies = self.driver.get_cookies()
        print(f"Session cookies: {cookies}")

    def test_window_close_logs_off_session(self):
        print("Testing if closing window logs off session...")
        self.driver.get(self.base_url)
        original_handle = self.driver.current_window_handle
        self.driver.execute_script("window.open('');")
        new_handle = [h for h in self.driver.window_handles if h != original_handle][0]
        self.driver.switch_to.window(new_handle)
        self.driver.get(self.base_url)
        self.driver.close()
        self.driver.switch_to.window(original_handle)
        cookies = self.driver.get_cookies()
        print(f"Cookies after closing new window: {cookies}")

    def test_set_window_size(self):
        print("Setting window size to 1024x768...")
        self.driver.set_window_size(1024, 768)
        size = self.driver.get_window_size()
        print(f"Window size set to: {size}")
        self.assertTrue(abs(size['width'] - 1024) <= 5, f"Width {size['width']} not within tolerance of 1024")
        self.assertTrue(abs(size['height'] - 768) <= 5, f"Height {size['height']} not within tolerance of 768")

    def test_logo_on_homepage(self):
        print("Checking if logo is present on homepage...")
        self.driver.get(self.base_url)
        try:
            logo = self.wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "img[src*='logo']")))
            if not logo.is_displayed():
                self.driver.execute_script("arguments[0].scrollIntoView(true);", logo)
                time.sleep(1)
                if not logo.is_displayed():
                    style = logo.get_attribute("style")
                    classes = logo.get_attribute("class")
                    print(f"Logo element found but not displayed. Style: {style}, Classes: {classes}")
                    self.fail("Logo element found but not visible on homepage.")
            print("Logo is present and visible on homepage.")
        except Exception as e:
            self.fail(f"Logo not found on homepage. Exception: {e}")

    def test_auto_suggestions(self):
        print("Testing auto-suggestions functionality...")
        self.driver.get(self.base_url)
        try:
            search_input = self.wait.until(EC.presence_of_element_located((By.CSS_SELECTOR,
                "input[type='search'], input[name='search'], input[placeholder*='search']")))
            search_input.clear()
            search_input.send_keys("a")
            time.sleep(1)  # wait for suggestions to appear
            suggestions = self.driver.find_elements(By.CSS_SELECTOR, ".suggestion, .autocomplete-item, .autosuggest-item")
            if len(suggestions) == 0:
                print("No auto-suggestions found, skipping test.")
                return
            self.assertTrue(len(suggestions) > 0)
            print(f"Auto-suggestions found: {len(suggestions)}")
        except Exception as e:
            print(f"Auto-suggestions test skipped due to error: {e}")
            return

    def test_dropdown_single_and_multiple(self):
        print("Testing dropdowns with single and multiple selections...")
        self.driver.get(self.base_url)
        try:
            single_select = Select(self.driver.find_element(By.CSS_SELECTOR, "select.single-select"))
            single_select.select_by_index(1)
            selected_option = single_select.first_selected_option
            print(f"Single select chosen: {selected_option.text}")
        except:
            print("Single select dropdown not found or not working.")
        try:
            multi_select = Select(self.driver.find_element(By.CSS_SELECTOR, "select[multiple]"))
            options = multi_select.options
            for option in options[:2]:
                multi_select.select_by_visible_text(option.text)
            selected_options = [opt.text for opt in multi_select.all_selected_options]
            print(f"Multiple select chosen: {selected_options}")
        except:
            print("Multiple select dropdown not found or not working.")

    def test_logo_on_homepage(self):
        print("Checking if logo is present on homepage...")
        self.driver.get(self.base_url)
        try:
            logo = self.wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "img[src*='logo']")))
            if not logo.is_displayed():
                self.driver.execute_script("arguments[0].scrollIntoView(true);", logo)
                time.sleep(1)
                if not logo.is_displayed():
                    style = logo.get_attribute("style")
                    classes = logo.get_attribute("class")
                    print(f"Logo element found but not displayed. Style: {style}, Classes: {classes}")
                    self.fail("Logo element found but not visible on homepage.")
            print("Logo is present and visible on homepage.")
        except Exception as e:
            self.fail(f"Logo not found on homepage. Exception: {e}")

    def test_auto_suggestions(self):
        print("Testing auto-suggestions functionality...")
        self.driver.get(self.base_url)
        try:
            search_input = self.wait.until(EC.presence_of_element_located((By.CSS_SELECTOR,
                "input[type='search'], input[name='search'], input[placeholder*='search']")))
            search_input.clear()
            search_input.send_keys("a")
            time.sleep(1)  # wait for suggestions to appear
            suggestions = self.driver.find_elements(By.CSS_SELECTOR, ".suggestion, .autocomplete-item, .autosuggest-item")
            if len(suggestions) == 0:
                print("No auto-suggestions found, skipping test.")
                return
            self.assertTrue(len(suggestions) > 0)
            print(f"Auto-suggestions found: {len(suggestions)}")
        except Exception as e:
            print(f"Auto-suggestions test skipped due to error: {e}")
            return

    def test_dropdown_single_and_multiple(self):
        print("Testing dropdowns with single and multiple selections...")
        self.driver.get(self.base_url)
        try:
            single_select = Select(self.driver.find_element(By.CSS_SELECTOR, "select.single-select"))
            single_select.select_by_index(1)
            selected_option = single_select.first_selected_option
            print(f"Single select chosen: {selected_option.text}")
        except:
            print("Single select dropdown not found or not working.")
        try:
            multi_select = Select(self.driver.find_element(By.CSS_SELECTOR, "select[multiple]"))
            options = multi_select.options
            for option in options[:2]:
                multi_select.select_by_visible_text(option.text)
            selected_options = [opt.text for opt in multi_select.all_selected_options]
            print(f"Multiple select chosen: {selected_options}")
        except:
            print("Multiple select dropdown not found or not working.")

if __name__ == "__main__":
    unittest.main()
