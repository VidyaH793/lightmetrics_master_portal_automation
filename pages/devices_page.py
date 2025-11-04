import time

from selenium.webdriver.common.by import By
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from base.base_driver import BaseDriver
from utilities.utils import Utils


class DevicesPage(BaseDriver):
    log = Utils.custom_logger(__name__)

    def __init__(self, driver):
        super().__init__(driver)
        self.driver = driver

    ############ Devices Page Locators  ###########
    device_page_validation = (By.XPATH, "//div//h3[text()='Device List']")
    account_search = (By.XPATH, "//input[@data-placeholder='Select Account']")
    fleet_name_selected = (By.XPATH, "//span[@class='text-fleetId' and text()='demo-account-1']")
    title_element = (By.XPATH, "//span[contains(text(), 'Total Devices')]")
    value_element = (By.XPATH, "(//span[contains(@class,'value')])[1]")
    # ---------------------- Master Portal: Devices Page Validation ----------------------

    def get_device_page_validation(self):
        return self.wait_for_element_is_visible(*self.device_page_validation)

    def is_devices_page_loaded(self, expected_url_part: str = "/devices") -> bool:
        """
        ✅ Validate that the Devices page is loaded by checking the current URL.
        """
        try:
            # Check URL
            actual_url = self.get_page_url()
            url_valid = expected_url_part in actual_url
            if url_valid:
                self.log.info(f"✅ Verified Devices Page loaded successfully: '{actual_url}'")
            else:
                self.log.error(f" Expected URL part '{expected_url_part}' not found in actual URL: '{actual_url}'")

            # Check Standard Event Settings header is visible
            header_element = self.get_device_page_validation()
            header_visible = header_element and header_element.is_displayed()
            if header_visible:
                self.log.info(f" Standard Event Settings header is visible: '{header_element.text.strip()}'")
            else:
                self.log.error(" Standard Event Settings header not visible or not found")

            return url_valid and header_visible
        except Exception as e:
            self.log.error(f" Exception while verifying Devices Page load: {e}")
            return False

    # ---------------------- Master Portal: Validate Search account on device page  ----------------------

    def get_account_search(self):
        return self.wait_until_element_is_clickable(*self.account_search)

    def get_fleet_name_selected(self):
        return self.wait_until_element_is_clickable(*self.fleet_name_selected)

    def get_total_devices(self):
        return self.wait_for_element_is_visible(*self.title_element)

    def search_fleet_account(self, fleet_name):
        try:
            search_input = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable(self.account_search)
            )
            search_input.clear()
            search_input.send_keys(fleet_name)

            # suggestion_xpath = f"//span[@class='text-fleetId' and normalize-space(text())='{fleet_name}']"
            suggestion_xpath = f"//mat-option[.//span[@class='text-fleetId' and contains(normalize-space(), '{fleet_name}')]]"

            # Wait until the dropdown appears
            fleet_option = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable((By.XPATH, suggestion_xpath))
            )

            # Scroll + JS click to avoid overlay issues
            self.driver.execute_script("arguments[0].scrollIntoView(true);", fleet_option)
            self.driver.execute_script("arguments[0].click();", fleet_option)

            self.log.info(f"✅ Fleet account '{fleet_name}' selected")
            return True

        except Exception:
            self.log.error(f" Could not search fleet account '{fleet_name}'")
            return False

    def validate_dashboard_metric(self, metric_name, log=None, fleet_name=None):
        try:
            if fleet_name:
                self.search_fleet_account(fleet_name)
            time.sleep(3)
            title_xpath = f"//span[contains(text(),'{metric_name}')]"
            value_xpath = f"{title_xpath}/following-sibling::span[contains(@class,'value')]"

            title_element = WebDriverWait(self.driver, 10).until(
                EC.visibility_of_element_located((By.XPATH, title_xpath))
            )
            value_element = WebDriverWait(self.driver, 10).until(
                EC.visibility_of_element_located((By.XPATH, value_xpath))
            )

            title_element.text.strip()
            raw_value = value_element.text.strip()

            clean_value = raw_value.replace("K", "000").split()[0]
            numeric_value = float(clean_value)

            assert numeric_value >= 0, f" Negative value for '{metric_name}': {raw_value}"

            msg = f"✅ {metric_name}: {numeric_value}"
            print(msg)
            if log: log.info(msg)
            return True

        except Exception as e:
            print(f" Error validating metric '{metric_name}'")
            if log: log.error(str(e))
            return False

    def get_accounts_next_page_btn(self):
        return self.wait_until_element_is_clickable(*self.accounts_next_page_btn)

    def handle_pagination_on_accounts_page(self):
        """
        Scrolls through the Accounts page to trigger lazy loading,
        and navigates through all pages using the paginator.
        Verifies that pagination works until the last page.
        """
        try:
            self.log.info(" Starting pagination on Accounts page...")
            self.page_scroll()

            # Loop through pages until the next button is disabled or not found
            while True:
                try:
                    next_btn = self.get_accounts_next_page_btn()
                    if next_btn.is_enabled():
                        self.get_accounts_next_page_btn()
                        next_btn.click()
                        self.log.info(" Clicked 'Next Page' button. Navigating to next page...")
                        self.page_scroll()
                        time.sleep(1)  # optional small pause
                    else:
                        self.log.info(" 'Next Page' button is disabled. Reached last page.")
                        break
                except Exception:
                    self.log.info(" 'Next Page' button not found. Reached last page.")
                    break

            self.log.info(" Pagination completed. All pages navigated successfully.")
            return True

        except Exception as e:
            self.log.error(f" Error while handling pagination: {e}", exc_info=True)
            return False







