import time

from selenium.webdriver.common.by import By

from base.base_driver import BaseDriver
from utilities.utils import Utils


class ConfigurationsPage(BaseDriver):
    log = Utils.custom_logger(__name__)

    def __init__(self, driver):
        super().__init__(driver)
        self.driver = driver

    ############ Configurations Page Locators  ###########
    config_page_validation = (By.XPATH, "//div[@role='tab' and .//label[text()='General']]")
    config_next_page_btn = (By.XPATH, "(// button[contains(@class ,'mat-paginator-navigation-next') and @ aria-label='Next page'])[1]")
    add_new_event_btn = (By.XPATH, "//button[contains(@class, 'mat-raised-button') and span[text()='ADD NEW EVENT']]")
    custom_event_id = (By.XPATH, "//input[@placeholder='Custom Event ID']")
    custom_event_name = (By.XPATH, "//input[@placeholder='Custom Event Name']")
    save_details_btn = (By.XPATH, "//button[normalize-space()='SAVE DETAILS']")
    edit_custom_event_icon = (By.XPATH, "//mat-icon[normalize-space(text())='edit']")

    # ---------------------- Master Portal: Configurations Page Validation ----------------------

    def get_config_page_validation(self):
        return self.wait_for_element_is_visible(*self.config_page_validation)

    def is_configurations_page_loaded(self, expected_url_part: str = "/configurations") -> bool:
        """
        ✅ Validate that the Configurations page is loaded by checking the current URL.
        """
        try:
            # Check URL
            actual_url = self.get_page_url()
            url_valid = expected_url_part in actual_url
            if url_valid:
                self.log.info(f"✅ Verified Configurations Page loaded successfully: '{actual_url}'")
            else:
                self.log.error(f" Expected URL part '{expected_url_part}' not found in actual URL: '{actual_url}'")

            # Check Standard Event Settings header is visible
            header_element = self.get_config_page_validation()
            header_visible = header_element and header_element.is_displayed()
            if header_visible:
                self.log.info(f" Standard Event Settings header is visible: '{header_element.text.strip()}'")
            else:
                self.log.error(" Standard Event Settings header not visible or not found")

            return url_valid and header_visible
        except Exception as e:
            self.log.error(f" Exception while verifying Configurations Page load: {e}")
            return False

    # ---------------------- Master Portal:Pagination ----------------------

    def get_config_next_page_btn(self):
        return self.wait_until_element_is_clickable(*self.config_next_page_btn)

    def handle_pagination_on_config_page(self):
        """
        Scrolls through the Configurations page to trigger lazy loading,
        and navigates through all pages using the paginator.
        Verifies that pagination works until the last page.
        """
        try:
            self.log.info(" Starting pagination on Configurations page...")
            self.page_scroll()

            # Loop through pages until the next button is disabled or not found
            while True:
                try:
                    next_btn = self.get_config_next_page_btn()
                    if next_btn.is_enabled():
                        self.get_config_next_page_btn()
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

    # ---------------------- Master Portal:Add New Event ----------------------

    def get_add_new_event_btn(self):
        return self.wait_until_element_is_clickable(*self.add_new_event_btn)

    def get_custom_event_id(self):
        return self.wait_for_element_is_visible(*self.custom_event_id)

    def get_custom_event_name(self):
        return self.wait_for_element_is_visible(*self.custom_event_name)

    def get_save_details_btn(self):
        return self.wait_until_element_is_clickable(*self.save_details_btn)

    def validate_add_new_event(self):
        """
            Creates a new custom event
        """
        try:
            self.log.info("🚀 Starting 'Add New Event' process...")
            self.get_add_new_event_btn().click()
            self.get_custom_event_id().send_keys("automation_test_event_1")
            self.get_custom_event_name().send_keys("Customer Event for testing automation")
            self.get_save_details_btn().click()

            self.log.info("✅ Add New Event operation completed successfully.")
            return True

        except Exception as e:
            self.log.error(f" Failed to add new event: {e}", exc_info=True)
            return False

    # ---------------------- Master Portal:Edit custom Event ----------------------

    def get_edit_custom_event_icon(self):
        return self.wait_until_element_is_clickable(*self.edit_custom_event_icon)

    def validate_edit_custom_event(self):
        """
            Edit custom Event
        """
        try:
            self.log.info("🚀 Edit custom event...")
            self.get_edit_custom_event_icon().click()
            event_name = self.get_custom_event_name()
            self.wait_for_element_is_visible(*self.custom_event_name)

            current_text = event_name.get_attribute("value") or ""
            append_value = "1"
            new_text = current_text + append_value

            self.log.info(f"Current Event name: '{current_text}', updating to: '{new_text}'")

            event_name.clear()
            event_name.send_keys(new_text)

            # Step 5: Click SAVE DETAILS button
            save_btn = self.get_save_details_btn()
            save_btn.click()

            self.log.info(" Event edit saved successfully.")

            return True

        except Exception as e:
            self.log.error(f" Could not edit event: {e}", exc_info=True)
            return False







