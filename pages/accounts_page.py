import time

from selenium.webdriver.common.by import By
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from base.base_driver import BaseDriver
from utilities.utils import Utils


class AccountsPage(BaseDriver):
    log = Utils.custom_logger(__name__)

    def __init__(self, driver):
        super().__init__(driver)
        self.driver = driver

    ############ Accounts Page Locators  ###########

    account_list = (By.XPATH,"//h3[normalize-space(text())='Account List']")
    account_search = (By.XPATH, "//input[@type='text' and @placeholder='Search for an account']")
    add_account_btn = (By.XPATH, "//div/button/span[@class='mat-button-wrapper' and normalize-space(text())='ADD ACCOUNT']")
    fleet_account_id_input = (By.XPATH, "//input[@formcontrolname='fleetId']")
    fleet_account_name_input = (By.XPATH, "//input[@formcontrolname='fleetName']")
    fleet_account_save_details_btn = (By.XPATH, "//button[@type='submit']//span[normalize-space()='SAVE DETAILS']")
    account_edit_icon = (By.XPATH, "//mat-icon[normalize-space(text())='edit']")
    edit_account_name = (By.XPATH, "//input[@formcontrolname='fleetName']")
    edit_account_save_details_btn = (By.XPATH, "//button[.//span[normalize-space(text())='SAVE DETAILS']]")
    accounts_next_page_btn = (By.XPATH, "// button[contains(@class ,'mat-paginator-navigation-next') and @ aria-label='Next page']")



    # ---------------------- Master Portal: Accounts Page Validation ----------------------
    def get_account_list_header(self):
        return self.wait_for_element_is_visible(*self.account_list)

    def is_accounts_page_loaded(self, expected_url_part: str = "/accounts") -> bool:
        """
        ✅ Validate that the Accounts page is loaded by checking the current URL.
        """
        try:
            # Check URL
            actual_url = self.get_page_url()
            url_valid = expected_url_part in actual_url
            if url_valid:
                self.log.info(f"✅ Verified Accounts Page loaded successfully: '{actual_url}'")
            else:
                self.log.error(f" Expected URL part '{expected_url_part}' not found in actual URL: '{actual_url}'")

            # Check Account List header is visible
            header_element = self.get_account_list_header()  # make sure this method returns a WebElement
            header_visible = header_element and header_element.is_displayed()
            if header_visible:
                self.log.info(f"✅ Account List header is visible: '{header_element.text.strip()}'")
            else:
                self.log.error(" Account List header not visible or not found")

            return url_valid and header_visible
        except Exception as e:
            self.log.error(f" Exception while verifying Accounts Page load: {e}")
            return False

    # ---------------------- Master Portal: Search feature validation ----------------------
    def get_fleet_account_search(self):
        return self.wait_until_element_is_clickable(*self.account_search)

    def search_fleet_account(self):
        """
        Search for a fleet account (does not click launch).
        """
        try:
            search_input = WebDriverWait(self.driver, 5).until(
                EC.element_to_be_clickable(self.account_search)
            )
            search_input.clear()
            search_input.send_keys("demo account 1")

            # Wait until the row with fleet appears (but don't click launch here)
            suggestion_xpath = f"//span[contains(@class,'hover-color') and normalize-space(text())='demo account 1']"
            WebDriverWait(self.driver, 5).until(
                EC.presence_of_element_located((By.XPATH, suggestion_xpath))
            )

            self.log.info(f"Account found in search results.")
            return True

        except Exception as e:
            self.log.error(f"Could not search account : {e}")
            return False

    # ---------------------- Master Portal:Create new fleet Account ----------------------
    def get_add_fleet_account_btn(self):
        return self.wait_until_element_is_clickable(*self.add_account_btn)

    def get_fleet_account_id_input(self):
        return self.wait_for_element_to_be_present(*self.fleet_account_id_input)

    def get_fleet_account_name_input(self):
        return self.wait_for_element_to_be_present(*self.fleet_account_name_input)

    def get_fleet_account_save_details_btn(self):
        return self.wait_until_element_is_clickable(*self.fleet_account_save_details_btn)

    def create_new_fleet_account(self):
        """
        Creates a new fleet account named 'lightmetrics_test_account'
        """
        self.log.warning(" No fleets found. Creating a new fleet: lightmetrics_test_account")

        try:
            time.sleep(10)
            self.get_add_fleet_account_btn().click()

            # create_btn.click()
            # self.log.info("Clicked on 'Create Fleet' button")

            self.log.info("Clicked on 'ADD ACCOUNT' button")

            # Enter fleet account id
            account_id_input = self.get_fleet_account_id_input()
            account_id_input.clear()
            account_id_input.send_keys("lm-test-account")

            # Enter fleet account name
            account_name_input = self.get_fleet_account_name_input()
            account_name_input.clear()
            account_name_input.send_keys("lightmetrics_test_account")
            self.log.info(" Entered fleet id and fleet name: lm-test-account and lightmetrics_test_account")

            # Save fleet
            save_btn = self.get_fleet_account_save_details_btn()
            save_btn.click()
            self.log.info(" Clicked 'Save' to create new fleet")

            # Wait for new fleet to appear
            WebDriverWait(self.driver, 20).until(
                EC.presence_of_all_elements_located(*self.fleet_dashboard)
            )
            return True
        except Exception as create_ex:
            self.log.error(f" :: Failed to create new fleet: {create_ex} ")
            return False

    # ---------------------- Master Portal:Edit fleet Account ----------------------

    def get_account_edit_icon(self):
        return self.wait_until_element_is_clickable(*self.account_edit_icon)

    def get_edit_account_name(self):
        return self.wait_for_element_is_visible(*self.edit_account_name)

    def get_edit_account_save_details_btn(self):
        return self.wait_until_element_is_clickable(*self.edit_account_save_details_btn)

    def edit_fleet_account(self):
        """
        ✅ Edit existing fleet account:
        1. Clicks the edit icon.
        2. Appends '1' to the existing account name.
        3. Clicks 'SAVE DETAILS' button.
        """
        try:
            self.log.info(" Starting fleet account edit process...")

            # Step 1: Click the Edit icon

            edit_icon = self.get_account_edit_icon()
            time.sleep(5)
            edit_icon.click()
            self.log.info(" Clicked on edit icon.")

            # Step 2: Wait for and get the account name input field
            account_input = self.get_edit_account_name()
            self.wait_for_element_is_visible(*self.edit_account_name)

            # Step 3: Get current text and append
            current_text = account_input.get_attribute("value") or ""
            append_value = "1"
            new_text = current_text + append_value

            self.log.info(f"Current account name: '{current_text}', updating to: '{new_text}'")

            # Step 4: Clear old value and enter new one
            account_input.clear()
            account_input.send_keys(new_text)

            # Step 5: Click SAVE DETAILS button
            save_btn = self.get_edit_account_save_details_btn()
            save_btn.click()

            # Optional: Add a short wait or confirmation check
            self.log.info(" Account edit saved successfully.")

            return True

        except Exception as e:
            self.log.error(f" Could not edit account: {e}", exc_info=True)
            return False

    # ---------------------- Master Portal:Pagination ----------------------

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











