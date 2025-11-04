import time
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains
from base.base_driver import BaseDriver
from pages.admin_page import AdminPage
from pages.master_home_page import MasterPortalHomePage
from utilities.utils import Utils
from urllib.parse import urlparse


class LoginPage(BaseDriver):
    log = Utils.custom_logger(__name__)

    def __init__(self, driver):
        super().__init__(driver)
        self.driver = driver

    # Locators (stored as tuples) for Master portal
    select_region_button = (By.XPATH, "//mat-select[@formcontrolname='region']")
    choose_region_option = (By.XPATH, "//span[@class='mat-option-text' and normalize-space(text())='USA']")
    username_field = (By.XPATH, "//input[@id='mat-input-0']")
    password_field = (By.XPATH, "//input[@id='mat-input-1']")
    master_signIn_button = (By.XPATH, "//span[normalize-space()='Sign In']")
    close_popup_lisa = (By.XPATH,"//mat-icon[normalize-space(text())='close' and @role='img' and contains(@class, 'mat-icon')]")

    # Locators (stored as tuples) for admin portal
    adminPage_username = (By.CSS_SELECTOR, "input[name='username']")
    adminPage_password = (By.CSS_SELECTOR, "input[name='password'][type='password']")
    adminPage_loginBtn = (By.XPATH, "//button[@type='submit' and normalize-space(.)='Sign in']")

    ######## Admin portal: Login (Element Getters (Encapsulation)) ########
    def get_admin_page_username(self):
        return self.wait_until_element_is_clickable(*self.adminPage_username)

    def get_admin_page_password(self):
        return self.wait_until_element_is_clickable(*self.adminPage_password)

    def get_admin_page_login_btn(self):
        return self.wait_until_element_is_clickable(*self.adminPage_loginBtn)

    def login_to_admin_page(self, username, password, retry=True):
        try:

            # ✅ Ensure DOM is fully loaded
            WebDriverWait(self.driver, 30).until(
                lambda d: d.execute_script("return document.readyState") == "complete"
            )

            # ✅ Wait for username input
            WebDriverWait(self.driver, 30).until(
                EC.visibility_of_element_located(self.adminPage_username)
            )

            self.get_admin_page_username().clear()
            self.get_admin_page_username().send_keys(username)
            self.get_admin_page_password().clear()
            self.get_admin_page_password().send_keys(password)
            self.get_admin_page_login_btn().click()

            # ✅ Wait until Profile button (successful login) is visible
            WebDriverWait(self.driver, 30).until(
                EC.presence_of_element_located((By.XPATH, "//button[@mattooltip='Profile']"))
            )

            self.log.info("Login to Admin Page successful ✅")
            return AdminPage(self.driver)

        except Exception:
            current_url = self.driver.current_url
            parsed_url = urlparse(current_url)
            base_url = f"{parsed_url.scheme}://{parsed_url.netloc}{parsed_url.path}"

            self.log.error(f"Login to Admin Page failed at URL: {base_url}")

            if retry:
                self.log.info("Refreshing page and retrying login once...")
                self.driver.refresh()
                return self.login_to_admin_page(username, password, retry=False)

            raise

    ######## Master portal: Login  ########

    def get_select_region_button(self):
        return self.wait_until_element_is_clickable(*self.select_region_button)

    def get_choose_region_option(self):
        return self.wait_for_element_is_visible(*self.choose_region_option)

    def get_username_field(self):
        return self.driver.find_element(*self.username_field)

    def get_password_field(self):
        return self.driver.find_element(*self.password_field)

    def get_master_sign_in_button(self):
        return self.wait_for_element_to_be_present(*self.master_signIn_button)

    # def login_to_master_page(self, username, password, retry=True):
    #     """
    #     ✅ Login to Master Portal with robust waits and retry once.
    #     """
    #     try:
    #         # Ensure page fully loaded
    #         WebDriverWait(self.driver, 30).until(
    #             lambda d: d.execute_script("return document.readyState") == "complete"
    #         )
    #
    #         # Wait for region selection
    #         WebDriverWait(self.driver, 30).until(
    #             EC.element_to_be_clickable(self.select_region_button)
    #         )
    #
    #         # Select region
    #         self.get_select_region_button().click()
    #         self.get_choose_region_option().click()
    #
    #         # Fill credentials
    #         self.get_username_field().clear()
    #         self.get_username_field().send_keys(username)
    #         self.get_password_field().clear()
    #         self.get_password_field().send_keys(password)
    #
    #         # Click Sign In
    #         self.get_master_sign_in_button().click()
    #         self.log.info("Clicked Sign In button.")
    #
    #         # Wait for login success indicator
    #         WebDriverWait(self.driver, 30).until(
    #             EC.presence_of_element_located(
    #                 (By.XPATH, "//img[@alt='LightMetrics' and contains(@src,'light-logo.svg')]")
    #             )
    #         )
    #
    #         self.log.info("Login to Master Portal successful ✅")
    #         return MasterPortalHomePage(self.driver)
    #
    #     except Exception as e:
    #         current_url = self.driver.current_url
    #         parsed_url = urlparse(current_url)
    #         base_url = f"{parsed_url.scheme}://{parsed_url.netloc}{parsed_url.path}"
    #         self.log.error(f"Login to Master Portal failed at URL: {base_url}. Error: {e}")
    #
    #         # ✅ Retry once — clean & minimal
    #         if retry:
    #             self.driver.refresh()
    #             time.sleep(2)
    #
    #             try:
    #                 # Re-select region before retry
    #                 WebDriverWait(self.driver, 20).until(
    #                     EC.element_to_be_clickable(self.select_region_button)
    #                 )
    #                 self.get_select_region_button().click()
    #                 self.get_choose_region_option().click()
    #
    #             except Exception as region_err:
    #                 self.log.warning(f"Region re-selection failed: {region_err}")
    #
    #             # Call the same function again — avoids code duplication
    #             return self.login_to_master_page(username, password, retry=False)
    #
    #         raise Exception("Login failed after retry.")

    def login_to_master_page(self, username, password, retry=True):
        """
        ✅ Login to Master Portal with robust waits and retry.
        Waits for full page load after signing in.
        """
        try:
            # ✅ Ensure initial DOM is fully loaded
            WebDriverWait(self.driver, 30).until(
                lambda d: d.execute_script("return document.readyState") == "complete"
            )

            # Wait for region selection button
            WebDriverWait(self.driver, 30).until(
                EC.element_to_be_clickable(self.select_region_button)
            )

            # Select region
            self.get_select_region_button().click()
            self.get_choose_region_option().click()

            # Fill credentials
            self.get_username_field().clear()
            self.get_username_field().send_keys(username)
            self.get_password_field().clear()
            self.get_password_field().send_keys(password)

            # Click Sign In
            self.get_master_sign_in_button().click()

            # ✅ Wait for full page load
            WebDriverWait(self.driver, 30).until(
                lambda d: d.execute_script("return document.readyState") == "complete"
            )

            # ✅ Wait for key homepage element (logo) to ensure portal is ready
            WebDriverWait(self.driver, 30).until(
                EC.visibility_of_element_located(
                    (By.XPATH, "//img[@alt='LightMetrics' and contains(@src,'light-logo.svg')]")
                )
            )

            self.log.info("Login to Master Portal successful ✅")

            # Close popup if present
            try:
                self.close_popup_if_present(self.close_popup_lisa, 15)
                time.sleep(3)
            except Exception as e:
                self.log.warning(f"No popup to close or failed to close popup: {e}")

            return MasterPortalHomePage(self.driver)

        except Exception as e:
            # Log current URL
            current_url = self.driver.current_url
            parsed_url = urlparse(current_url)
            base_url = f"{parsed_url.scheme}://{parsed_url.netloc}{parsed_url.path}"
            self.log.error(f"Login failed at URL: {base_url}. Error: {e}")

            # Retry once
            if retry:
                self.log.info("Refreshing page and retrying login once...")
                self.driver.refresh()
                return self.login_to_master_page(username, password, retry=False)

            raise



