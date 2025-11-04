import time
from selenium.common import TimeoutException
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.common.keys import Keys
from base.base_driver import BaseDriver
from selenium.webdriver.support import expected_conditions as EC

from pages.master_home_page import MasterPortalHomePage
from utilities.utils import Utils
from selenium.webdriver.common.by import By



class AdminPage(BaseDriver):
    log = Utils.custom_logger(__name__)

    def __init__(self, driver):
        super().__init__(driver)
        self.driver = driver

    ############ Admin Page Locators  ###########
    dropdown_button = (By.XPATH,"//app-header//mat-toolbar[contains(@class,'header')]//button/following-sibling::div/button/span/mat-icon/following-sibling::mat-icon")
    customer_name_input = (By.XPATH, "//input[@data-placeholder='Enter customer name']")
    dropdown_container = (By.XPATH, "//div[@role='listbox']")
    list_of_customer = (By.XPATH, "//div[@role='listbox']//mat-option")
    customer_tsp_name = (By.XPATH, "//span[@class='mat-option-text' and normalize-space(text())='lmqatesting2']")
    apply_button = (By.XPATH, "//div[@fxlayoutalign='end center']//button[.//span[text()='Apply']]")
    main_menu_btn = (By.XPATH, "//button[@aria-haspopup='menu']")
    master_portal_login_btn  = (By.XPATH, "//span[text()='Master Portal Login']/..")
    master_portal_name  = (By.XPATH, "//mat-toolbar[contains(@class,'header')]/div[2]/span")
    close_popup_lisa = (By.XPATH, "//mat-icon[normalize-space(text())='close' and @role='img' and contains(@class, 'mat-icon')]")
    # logout = (By.XPATH, "//button[@role='menuitem']/span[text()='Logout']")


    ########### Validate the Admin page title ###########

    def verify_admin_page_title(self, expected_title="Admin Portal"):
        """
        ✅ Validate Admin page title.
        """
        actual_title = self.get_page_title()

        if expected_title in actual_title:
            self.log.info(f" Verified Admin Page title: '{actual_title}'")
            return True
        else:
            self.log.error(f" Expected title '{expected_title}' not in actual: '{actual_title}'")
            return False

    ########### Select customer from dropdown in Admin page ###########

    def get_dropdown_button(self):
        return self.wait_until_element_is_clickable(*self.dropdown_button)

    # def get_customer_tsp_name(self):
    #     return self.wait_for_element_to_be_present(*self.customer_tsp_name)

    def get_tsp_applied(self):
        return self.wait_until_element_is_clickable(*self.apply_button)


    def select_customer(self, customer_names, max_retries=3):
        try:
            if isinstance(customer_names, str):
                customer_names = [customer_names]
            dropdown_btn = self.get_dropdown_button()
            WebDriverWait(self.driver, 5).until(EC.element_to_be_clickable(dropdown_btn)).click()
            time.sleep(0.5)
            for name in customer_names:
                selected = False
                retries = 0
                while not selected and retries < max_retries:
                    try:
                        input_field = WebDriverWait(self.driver, 7).until(
                            EC.element_to_be_clickable(self.customer_name_input))
                        input_field.clear()
                        time.sleep(0.2)
                        for char in name:
                            input_field.send_keys(char)
                            time.sleep(0.15)
                        # Wait for suggestion to appear
                        suggestion_xpath = f"//mat-option//span[normalize-space(text())='{name}']"
                        WebDriverWait(self.driver, 7).until(
                            EC.visibility_of_element_located((By.XPATH, suggestion_xpath))
                        )
                        # Prefer keyboard selection for Angular overlays:
                        input_field.send_keys(Keys.ARROW_DOWN)
                        input_field.send_keys(Keys.ENTER)
                        self.log.info(f"✅ Selected customer: {name}")
                        selected = True
                    except TimeoutException:
                        retries += 1
                        self.log.warning(f" Suggestion for '{name}' not found. Retry {retries}/{max_retries}...")
                        if retries < max_retries:
                            time.sleep(1)
                            WebDriverWait(self.driver, 5).until(EC.element_to_be_clickable(dropdown_btn)).click()
                            time.sleep(0.5)
                        else:
                            self.log.error(f" Could not select customer '{name}' after {max_retries} retries.")
                            raise
            # Click Apply
            apply_btn = WebDriverWait(self.driver, 7).until(EC.element_to_be_clickable(self.apply_button))
            apply_btn.click()
        except Exception:
            self.log.error(f" Failed to select customer '{customer}' from the dropdown.")
            raise

    ########### Navigate to master portal from the admin page ###########

    def get_admin_main_menu_clicked(self):
        return self.wait_until_element_is_clickable(*self.main_menu_btn )

    def get_master_portal_login_btn (self):
        return self.wait_until_element_is_clickable(*self.master_portal_login_btn)

    def get_master_portal_title(self):
        return self.wait_until_element_is_clickable(*self.master_portal_title)


    def navigate_to_master_portal(self, customer_name, max_retries=3):
        """
        Navigate to Master Portal from Admin page and close chatbot if it appears.
        Retries with page refresh if loading fails.
        """
        self.select_customer(customer_name)
        self.log.info("Navigating to Master Portal...")

        self.get_admin_main_menu_clicked().click()
        self.get_master_portal_login_btn().click()

        # Wait for new window/tab
        self.wait.until(lambda d: len(d.window_handles) > 1)
        current_handle = self.driver.current_window_handle
        new_window = [h for h in self.driver.window_handles if h != current_handle][0]
        self.driver.switch_to.window(new_window)
        self.log.info("Switched to Master Portal successfully.")

        master_portal_page = MasterPortalHomePage(self.driver)

        retries = 0
        while retries < max_retries:
            try:
                WebDriverWait(self.driver, 15).until(
                    EC.visibility_of_element_located(self.master_portal_name),
                    message="Timed out waiting for Master Portal to load."
                )
                # Extra validation
                if master_portal_page.is_master_portal_loaded():
                    self.log.info("✅ Master Portal page loaded successfully.")
                    # Close chatbot if present
                    self.close_popup_if_present(self.close_popup_lisa)
                    return master_portal_page
            except TimeoutException:
                retries += 1
                # self.log.warning(f" Master Portal not ready. Retry {retries}/{max_retries}...")
                if retries < max_retries:
                    # Refresh and retry
                    self.driver.refresh()
                    time.sleep(3)
                else:
                    self.log.error(" Master Portal failed to load after retries.")
                    raise

        return None
