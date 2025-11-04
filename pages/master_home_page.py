import time

from selenium.common import StaleElementReferenceException, NoSuchElementException, TimeoutException, \
    ElementClickInterceptedException
from selenium.webdriver.common.by import By
from datetime import datetime
import pytest_check as check
from selenium.webdriver.support.wait import WebDriverWait

from base.base_driver import BaseDriver
from pages.accounts_page import AccountsPage
from pages.configurations_page import ConfigurationsPage
from pages.devices_page import DevicesPage
from utilities.utils import Utils

class MasterPortalHomePage(BaseDriver):
    log = Utils.custom_logger(__name__)
    def __init__(self, driver):
        super().__init__(driver)
        self.driver = driver

#Locators
    homepage_validation = (By.XPATH, "//img[@alt='LightMetrics' and contains(@src, 'light-logo.svg')]")
    click_calendar_icon = (By.XPATH, "//*[name()='path' and contains(@d,'M19 3h-1V1')]")
    date_start_str_value = (By.XPATH, "//input[@formcontrolname='startDate']")
    date_end_str_value = (By.XPATH, "//input[@formcontrolname='endDate']")
    date_from_recommended_list = (By.XPATH, "//mat-date-range-input[@role='group']")
    dashboard_tiles =(By.CSS_SELECTOR, "div.card-title")
    dashboard_tiles_value = (By.CSS_SELECTOR, "div.card-text")
    click_event_dropdown = (By.XPATH, "//div[@class='mat-select-arrow-wrapper ng-tns-c181-21']")
    event_list = (By.XPATH, "//span[@class='mat-option-text']")
    click_sub_event_dropdown = (By.XPATH, "//div[@class='event-selector']/div")
    actual_subevent_text = (By.XPATH,"(//div[contains(@class, 'details')]//span[contains(text(), '(')])[1]")
    actual_event_text = (By.XPATH, "(//span[@class='event-name text'])[1]")
    master_portal_version = (By.XPATH, "//mat-chip-list[@class='mat-chip-list ng-star-inserted']/div/mat-chip")
    master_portal_name = (By.XPATH,"//mat-chip-list[@class='mat-chip-list ng-star-inserted']/preceding-sibling::button/parent::div/following-sibling::div/span")
    # toolbar_menu = (By.XPATH, "//app-home[@class='ng-star-inserted']//app-header/mat-toolbar/div[2]/span")
    toggle_menu = (By.XPATH, "(//button[.//mat-icon[text()='menu']])[1]")
    side_menu = (By.XPATH, "//mat-sidenav[contains(@class, 'mat-sidenav')]")
    accounts_tab = (By.XPATH, "//span[normalize-space()='Accounts']")
    account_search = (By.XPATH, "//input[@type='text' and @placeholder='Search for an account']")
    next_page = (By.XPATH, "//button[contains(@aria-label,'Next Page') or contains(@aria-label,'Next page')]")
    fleet_dashboard = (By.XPATH,"//td[contains(@class, 'mat-column-actions')]//button[.//mat-icon[text()='open_in_new']]")
    search_account_input_field = (By.CSS_SELECTOR, "#mat-input-0")
    add_account_btn = (By.XPATH, "//button[.//span[normalize-space(text())='ADD ACCOUNT']]")
    event_summary_card =(By.XPATH,"//div/mat-card[@id='incident-summary']")
    event_trend_card =(By.XPATH,"//div/mat-card[@id='incident-trend']")
    configurations_tab =(By.XPATH, "//span[normalize-space()='Configurations']")
    devices_tab = (By.XPATH, "//span[normalize-space()='Devices']")
    # ---------------------- Master Portal: Home Page Validation ----------------------
    def is_master_portal_loaded(self, expected_title="Master Portal"):
        """
        ✅ Validate master page title.
        """
        actual_title = self.get_page_title()

        if expected_title in actual_title:
            self.log.info(f" Verified Master Page title: '{actual_title}'")
            return True
        else:
            self.log.error(f" Expected title '{expected_title}' not in actual: '{actual_title}'")
            return False

    #---------------------- Master Portal:Validate the Master Fleet name and the version ----------------------
    def get_master_portal_name(self):
        return self.wait_for_element_is_visible(*self.master_portal_name)

    def get_master_portal_version(self):
        return self.wait_for_element_is_visible(*self.master_portal_version)

    def validate_master_name(self):
        """
        ✅ Validate that the Master Portal name is displayed.
        """
        try:
            master_title_element = self.get_master_portal_name()

            if master_title_element and master_title_element.is_displayed():
                portal_name = master_title_element.text.strip()
                self.log.info(f" Master Portal Name: '{portal_name}'")
                return True
            else:
                self.log.warning(" Master Portal name found but not visible or is None.")
                return False
        except (NoSuchElementException, TimeoutException, AttributeError):
            self.log.error(f" Master Portal name not found or inaccessible")
            return False

    def compare_master_version(self, expected_version):
        """
        ✅ Compares the actual Master Portal version displayed on the UI with the expected version.
        """
        # expected_version = "v5.27.1"

        try:
            version_element = self.get_master_portal_version()
            print(f"Actual version is: {version_element}")

            if version_element and version_element.is_displayed():
                actual_version = version_element.text.strip()

                if Utils.compare_versions(actual_version, expected_version):
                    self.log.info(f" Master Portal version matched: {expected_version}")
                    return True
                else:
                    self.log.error(f" Master Portal version mismatch. Expected: {expected_version}, Actual: {actual_version}")
                    return False
            else:
                self.log.warning(" Master Portal version element is not visible or is None.")
                return False

        except Exception:
            self.log.error(" Exception occurred while comparing Master Portal version.")
            return False

    #---------------- Master Portal: Dashboard tiles validations -----------------------
    def get_dashboard_tiles(self):
        return self.wait_for_elements_are_visible(*self.dashboard_tiles)

    def get_dashboard_tiles_value(self):
        return self.wait_for_elements_are_visible(*self.dashboard_tiles_value)

    def verify_dashboard_tiles_displayed(self, expected_tiles):
        titles = self.get_dashboard_tiles()
        values = self.get_dashboard_tiles_value()

        Utils.validate_dashboard_tiles(expected_tiles, titles, values, logger=self.log)
        return True

    #---------------- Master Portal: Select date range for all the filters and validate -----------------------
    def get_calender_icon(self):
        return self.wait_until_element_is_clickable(*self.click_calendar_icon)

    def get_date_range_option(self,label):
        select_date_range_field = f"//mat-list-option//div[@class='mat-list-text' and normalize-space(text())='{label}']"
        return self.wait_until_element_is_clickable(By.XPATH, select_date_range_field, timeout=15)

    def get_start_date_field_value(self):
        return self.wait_for_element_is_visible(*self.date_start_str_value).get_attribute("value").strip()

    def get_end_date_field_value(self):
        return self.wait_for_element_is_visible(*self.date_end_str_value).get_attribute("value").strip()

    def get_custom_start_date_field_value(self, start_date):
        custom_start_date_value = f"//button[@aria-label='{start_date}']"
        element = self.wait_until_element_is_clickable(By.XPATH, custom_start_date_value)
        return element.get_attribute("aria-label")

    # def get_custom_end_date_field_value(self, end_date):
    #     custom_end_date_value = f"//button[@aria-label='{end_date}']"
    #     return self.wait_until_element_is_clickable(By.XPATH, custom_end_date_value)

    def get_custom_end_date_field_value(self, end_date):
        custom_end_date_value = f"//button[@aria-label='{end_date}']"
        element = self.wait_until_element_is_clickable(By.XPATH, custom_end_date_value)
        return element.get_attribute("aria-label")

    # def getDateFromRecommendedList(self):
    #     elements = self.driver.find_elements(*self.date_from_recommended_list)
    #     return [el.text.strip().split(" ")[0] for el in elements if el.text.strip()]

    # TO handle staleElementException
    def get_date_from_recommended_list(self):
        locator = self.date_from_recommended_list
        self.wait_for_elements_are_present(*locator)
        fresh_elements = self.driver.find_elements(*locator)

        result = []
        for el in fresh_elements:
            try:
                text = el.text.strip()
                if text and text != "–":
                    result.append(text.split(" ")[0])
            except StaleElementReferenceException:
                self.log.warning(" Skipped stale element while extracting date from recommended list.")
        return result

    # def select_date_range(self, label: str):
    #     self.get_calender_icon().click()
    #     time.sleep(0.5)
    #     self.get_date_range_option(label).click()

    def select_date_range(self, label: str):
        """
        Selects a date range in the Master Portal calendar.
        1️⃣ Scroll to calendar icon until visible and click it.
        2️⃣ Click the desired date range option.
        3️⃣ Wait for the page/content to fully load.
        4️⃣ Verify the selected label is applied.
        """
        # Scroll to calendar icon and click
        calendar_icon = self.get_calender_icon()
        # try:
        #     self.scroll_to_element_fully(calendar_icon, offset=20)
        # except Exception as e:
        #     self.log.warning(f"⚠ Could not scroll to calendar icon: {e}")

        # try:
        #     calendar_icon.click()
        # except ElementClickInterceptedException:
        #     self.log.warning("⚠ Click intercepted, retrying...")
        #     self.driver.execute_script("window.scrollBy(0, 100);")
        #     time.sleep(0.3)
        calendar_icon.click()

        time.sleep(0.5)  # short wait for the options to appear

        # Click the date range option
        date_option = self.get_date_range_option(label)
        try:
            self.scroll_to_element_fully(date_option, offset=-20)
        except Exception as e:
            self.log.warning(f"⚠ Could not scroll to date option: {e}")

        try:
            date_option.click()
        except ElementClickInterceptedException:
            self.log.warning("⚠ Date option click intercepted, retrying...")
            self.driver.execute_script("window.scrollBy(0, -20);")
            time.sleep(0.3)
            date_option.click()

        # ✅ Wait for page/content to fully load after selecting option
        WebDriverWait(self.driver, 30).until(
            lambda d: d.execute_script("return document.readyState") == "complete"
        )

        # ✅ Optionally, wait for a specific element that updates after filter
        # Example: wait until a label in the UI reflects the selected date range
        selected_label_element = self.get_date_range_option(label)  # implement this
        WebDriverWait(self.driver, 10).until(
            lambda d: selected_label_element.text.strip() == label
        )

        self.log.info(f"📅 Date range '{label}' selected successfully.")

    def verify_date_filter(self, label: str, start_date=None, end_date=None):
        if label.lower() != "custom":
            get_start_fn = self.get_start_date_field_value
            get_end_fn = self.get_end_date_field_value
        else:
            get_start_fn = lambda: self.get_custom_start_date_field_value(start_date)
            get_end_fn = lambda: self.get_custom_end_date_field_value(end_date)

        return Utils.verify_filtered_dates(
            label=label,
            select_range_fn=lambda lbl: self.select_date_range(label),
            # select_range_fn=self.select_date_range(label),
            get_start_fn=get_start_fn,
            get_end_fn=get_end_fn,
            get_dates_fn=self.get_date_from_recommended_list,
            logger=self.log
        )

        #//span[@class='mat-option-text' and text()='Drowsy Driving']

    # def verify_date_range(self, label: str):
    #     """
    #      Verifies that all dates displayed in the UI fall within the selected calendar filter range.
    #      :param label: The date range label like 'Past 3 days'
    #      """
    #     self.log.info(f"📅 Verifying date filter: {label}")
    #     self.selectDateRange(label)
    #
    #     start_date = datetime.strptime(self.getStartDateFieldValue(), "%m/%d/%Y").date()
    #     end_date = datetime.strptime(self.getEndDateFieldValue(), "%m/%d/%Y").date()
    #
    #     self.log.debug(f"Start: {start_date}, End: {end_date}")
    #
    #     for date_str in self.getDateFromRecommendedList():
    #         filtered_date = datetime.strptime(date_str, "%m/%d/%Y").date()
    #         self.log.debug(f"Parsed: {filtered_date}")
    #         if start_date <= filtered_date <= end_date:
    #             self.log.info(f"✅ {filtered_date} is within {label}")
    #         else:
    #             msg = f"⚠️ {filtered_date} is OUTSIDE range ({start_date} - {end_date})"
    #             self.log.warning(msg)
    #             check.is_true(False, msg)

    # ---------------- Master Portal:Event Summary Card-----------------------
    def get_event_summary_card(self):
        return self.wait_for_element_to_be_present(*self.event_summary_card)

    def validate_presence_of_event_summary_card(self):
        """
            ✅ Validate the Master Portal Event summary card is displayed.
        """
        try:
            event_summary_card = self.get_event_summary_card()

            if event_summary_card and event_summary_card.is_displayed():
                self.log.info(f" Master Portal Event Summary Card: '{event_summary_card}'")
                return True
            else:
                self.log.warning(" Master Portal Event Summary Card found but not visible or is None.")
                return False
        except (NoSuchElementException, TimeoutException, AttributeError):
            self.log.error(f" Master Portal Event Summary Card not found or inaccessible")
            return False

    # ---------------- Master Portal:Event Trend Card-----------------------
    def get_event_trend_card(self):
        return self.wait_for_element_to_be_present(*self.event_trend_card)

    def validate_presence_of_event_trend_card(self):
        """
            ✅ Validate the Master Portal Event summary card is displayed.
        """
        try:
            event_trend_card = self.get_event_trend_card()

            if event_trend_card and event_trend_card.is_displayed():
                self.log.info(f" Master Portal Event Trend Card: '{event_trend_card}'")
                return True
            else:
                self.log.warning(" Master Portal Event Trend Card found but not visible or is None.")
                return False
        except (NoSuchElementException, TimeoutException, AttributeError):
            self.log.error(f" Master Portal Event Trend Card not found or inaccessible")
            return False

    ######################### Navigate to Accounts page##################

    def get_accounts_tab(self):
        return self.wait_until_element_is_clickable(*self.accounts_tab)

    def navigate_to_accounts_tab(self):
        self.ensure_sidebar_expanded(self.side_menu, self.toggle_menu)
        self.get_accounts_tab().click()
        WebDriverWait(self.driver, 10).until(
            lambda d: '/accounts' in d.current_url
        )
        return AccountsPage(self.driver)

    ######################### Navigate to Configurations page##################

    def get_configurations_tab(self):
        return self.wait_until_element_is_clickable(*self.configurations_tab)

    def navigate_to_configurations_tab(self):
        self.ensure_sidebar_expanded(self.side_menu, self.toggle_menu)
        self.get_configurations_tab().click()
        WebDriverWait(self.driver, 10).until(
            lambda d: '/configurations' in d.current_url
        )
        return ConfigurationsPage(self.driver)

    ######################### Navigate to Configurations page##################

    def get_devices_tab(self):
        return self.wait_until_element_is_clickable(*self.devices_tab)

    def navigate_to_devices_tab(self):
        self.ensure_sidebar_expanded(self.side_menu, self.toggle_menu)
        self.get_devices_tab().click()
        WebDriverWait(self.driver, 10).until(
            lambda d: '/devices' in d.current_url
        )
        return DevicesPage(self.driver)









