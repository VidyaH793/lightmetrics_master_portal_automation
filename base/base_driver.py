import time
from pathlib import Path
from selenium.webdriver import ActionChains
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import NoSuchElementException, ElementClickInterceptedException, TimeoutException, \
    ElementNotInteractableException, StaleElementReferenceException
from typing import List

from selenium.webdriver.remote.webelement import WebElement

from utilities.utils import Utils


class BaseDriver:
    def __init__(self, driver):
        self.log = Utils.custom_logger(__name__)
        self.driver = driver
        self.wait = WebDriverWait(driver, 10)

    def get_page_title(self) -> str:
        """
        Returns the current page title.
        Can be used for assertions in page classes or test files.
        """
        try:
            page_title = self.driver.title.strip()
            self.log.info(f"📄 Captured Page Title: {page_title}")
            return page_title
        except Exception as e:
            self.log.error(f" Failed to capture page title: {e}")
            raise

    def get_page_url(self) -> str:
        """
        Returns the current page URL.
        """
        try:
            current_url = self.driver.current_url
            self.log.info(f"📄 Captured Page URL: {current_url}")
            return current_url
        except Exception as e:
            self.log.error(f" Failed to capture page URL: {e}")
            raise

    def page_scroll(self, direction: str = "down"):
        """
            Purpose:
                Scrolls the whole page from top → bottom until no more content is loaded.
                Commonly used for infinite scroll pages (e.g., dashboards, feeds, lazy-loaded lists).
        """
        prev_height = self.driver.execute_script("return document.body.scrollHeight")
        while True:
            self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(2)
            new_height = self.driver.execute_script("return document.body.scrollHeight")
            if new_height == prev_height:
                break
            prev_height = new_height
            time.sleep(2)

    def scroll_to_element(self, element):
        """
        Scrolls the page until the element is in view: element will be placed roughly in the middle of the viewport.
        """
        try:
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", element)
            self.log.info("Scrolled to element successfully.")
        except Exception as e:
            self.log.warning(f"Could not scroll to element: {e}")

    def scroll_to_element_fully(self, element, offset=100):
        """
        Smooth scroll element into view and adjust offset to ensure full visibility.
        """
        self.driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'start'});", element)
        self.driver.execute_script(f"window.scrollBy(0, {offset});")



    def wait_for_overlay_to_disappear(self, timeout=5, overlay_selector=".cdk-overlay-backdrop, .loading-spinner"):
        """
        Waits until the specified overlay/backdrop element is no longer present in the DOM.
        """
        try:
            WebDriverWait(self.driver, timeout).until_not(
                EC.presence_of_element_located((By.CSS_SELECTOR, overlay_selector))
            )
            self.log.info(f"Overlay/backdrop '{overlay_selector}' cleared before interaction.")
            return True
        except TimeoutException:
            self.log.warning(f"Overlay/backdrop '{overlay_selector}' still present after {timeout}s timeout.")
            return False


    def wait_for_page_load(self, timeout=90):  # ⬅ Increased timeout
        try:
            WebDriverWait(self.driver, timeout).until(
                lambda driver: driver.execute_script("return document.readyState") == "complete"
            )
            self.log.info("✅ Page load complete.")
        except TimeoutException:
            self.log.warning("⚠ Timeout waiting for page to fully load.")


    # def select_from_dynamic_dropdown(self, input_locator, listbox_locator, options_locator,
    #                                  value_to_select: str) -> bool:
    #     """
    #     Generic method to select an item from a dynamic dropdown.
    #
    #     :param input_locator: Tuple (By, locator) - the search input field
    #     :param listbox_locator: Tuple (By, locator) - the dropdown container (e.g., <div role='listbox'>)
    #     :param options_locator: Tuple (By, locator) - the individual dropdown options (e.g., mat-option)
    #     :param value_to_select: Value to type and match from options
    #     :return: True if selection was successful, else raises NoSuchElementException
    #     """
    #
    #     input_field = self.wait_for_element_is_visible(*input_locator)
    #     input_field.clear()
    #     input_field.send_keys(value_to_select)
    #
    #     try:
    #         # ✅ Wait for the dropdown container to be visible
    #         WebDriverWait(self.driver, 10).until(
    #             EC.visibility_of_element_located(listbox_locator)
    #         )
    #     except TimeoutException:
    #         self.log.warning("⚠ Dropdown container did not appear in time.")
    #         raise
    #
    #     # ✅ Wait for options to be present inside the dropdown
    #     self.wait_for_elements_are_present(*options_locator)
    #
    #     options = self.driver.find_elements(*options_locator)
    #     self.log.info(f" Found {len(options)} options in dynamic dropdown")
    #
    #     for option in options:
    #         option_text = option.text.strip()
    #         self.log.debug(f" Checking option: {option_text}")
    #         if option_text.lower() == value_to_select.lower():
    #             self.driver.execute_script("arguments[0].scrollIntoView(true);", option)
    #             option.click()
    #             self.log.info(f" Selected option: {option_text}")
    #             return True
    #
    #     raise NoSuchElementException(f" '{value_to_select}' not found in dropdown options.")

    def select_from_dynamic_dropdown(self, input_locator, listbox_locator, options_locator, value_to_select: str,
                                     timeout=15):
        """
        Robust method to select an item from a dynamic dropdown.
        """
        input_field = self.wait_for_element_is_visible(*input_locator)
        input_field.clear()
        input_field.send_keys(value_to_select.strip())

        try:
            # Wait until dropdown container is visible
            WebDriverWait(self.driver, timeout).until(
                EC.visibility_of_element_located(listbox_locator)
            )
        except TimeoutException:
            self.log.warning(f"⚠ Dropdown container did not appear in time for value '{value_to_select}'")
            raise

        try:
            # Wait until the desired option appears inside dropdown
            option_locator = (options_locator[0],
                              f"{options_locator[1]}//*[normalize-space(text())='{value_to_select.strip()}']")
            selected_option = WebDriverWait(self.driver, timeout).until(
                EC.element_to_be_clickable(option_locator)
            )
            self.driver.execute_script("arguments[0].scrollIntoView(true);", selected_option)
            selected_option.click()
            self.log.info(f"✅ Selected option: {value_to_select}")
            return True

        except TimeoutException:
            # Fallback: try finding option manually
            options = self.driver.find_elements(*options_locator)
            for option in options:
                if option.text.strip().lower() == value_to_select.strip().lower():
                    self.driver.execute_script("arguments[0].scrollIntoView(true);", option)
                    option.click()
                    self.log.info(f"✅ Selected option (fallback): {value_to_select}")
                    return True

            raise NoSuchElementException(f" '{value_to_select}' not found in dropdown options")

    # def close_popup_if_present(self, locator: tuple, timeout: int = 5):
    #     """
    #     Generic method to close a popup if it appears.
    #
    #     Args:
    #         locator (tuple): Selenium locator for the close button, e.g., (By.XPATH, "//button[@class='close']")
    #         timeout (int): Maximum wait time to check for popup
    #     """
    #     try:
    #         popup_close_btn = WebDriverWait(self.driver, timeout).until(
    #             EC.element_to_be_clickable(locator)
    #         )
    #         popup_close_btn.click()
    #         self.log.info("Popup closed successfully.")
    #         return True
    #     except Exception:
    #         self.log.info("No popup appeared.")
    #         return False
    def close_popup_if_present(self, locator: tuple, timeout: int = 5, retries: int = 2):
        """
        Generic method to close a popup if it appears.

        Args:
            locator (tuple): Selenium locator for the close button,
                             e.g., (By.XPATH, "//button[@class='close']")
            timeout (int): Maximum wait time to check for popup
            retries (int): How many times to retry closing the popup if it fails
        """
        for attempt in range(retries):
            try:
                # Wait for popup close button to be visible and clickable
                popup_close_btn = WebDriverWait(self.driver, timeout).until(
                    EC.element_to_be_clickable(locator)
                )
                # Sometimes a small delay helps with animation overlays
                time.sleep(0.5)
                popup_close_btn.click()
                self.log.info(f"Popup closed successfully (attempt {attempt + 1}).")
                return True

            except TimeoutException:
                self.log.debug("No popup appeared within timeout.")
                return False

            except (ElementClickInterceptedException, StaleElementReferenceException) as e:
                self.log.warning(f"Attempt {attempt + 1}: Could not click popup close button. Retrying... ({e})")
                time.sleep(1)  # Wait and retry once more

            except Exception as e:
                self.log.error(f"Unexpected error while closing popup: {e}")
                return False

        self.log.info("Popup not closed after retries.")
        return False

    def has_sub_events(self, event_element, sub_event_locator) -> bool:
        try:
            sub_events = event_element.find_elements(*sub_event_locator)
            return len(sub_events) > 0
        except NoSuchElementException:
            return False

    def wait_until_element_is_clickable(self, by, locator, timeout=15):
        element = WebDriverWait(self.driver, timeout).until(
            EC.element_to_be_clickable((by, locator))
        )
        self.driver.execute_script("arguments[0].scrollIntoView(true);", element)
        return element

    # def wait_until_element_is_clickable(self, locator_type, locator, timeout=25) -> WebElement:
    #     """
    #     Waits for an element to be clickable on the page.
    #     """
    #     try:
    #         return WebDriverWait(self.driver, timeout).until(
    #             EC.element_to_be_clickable((locator_type, locator))
    #         )
    #     except TimeoutException:
    #         self.log.error(f"Element not clickable: {locator}")
    #         raise

    def wait_for_element_to_be_present(self, locator_type, locator, timeout=25) -> WebElement:
        """
        Waits for an element to be present in the DOM.
        """
        try:
            return WebDriverWait(self.driver, timeout).until(
                EC.presence_of_element_located((locator_type, locator))
            )
        except TimeoutException:
            self.log.error(f"Element not present: {locator}")
            raise

    def wait_for_elements_are_present(self, locator_type, locator, timeout=25) -> List[WebElement]:
        """
        Waits for all elements matching the locator to be present in the DOM.
        """
        try:
            return WebDriverWait(self.driver, timeout).until(
                EC.presence_of_all_elements_located((locator_type, locator))
            )
        except TimeoutException:
            self.log.error(f"Elements not present: {locator}")
            raise

    def wait_for_element_is_visible(self, locator_type, locator, timeout=25) -> WebElement:
        """
        Waits for an element to be visible on the page.
        """
        try:
            return WebDriverWait(self.driver, timeout).until(
                EC.visibility_of_element_located((locator_type, locator))
            )
        except TimeoutException:
            self.log.error(f"Element not visible: {locator}")
            raise

    def wait_for_elements_are_visible(self, locator_type, locator, timeout=30) -> List[WebElement]:
        """
        Waits for all elements matching the locator to be visible on the page.
        """
        try:
            return WebDriverWait(self.driver, timeout).until(
                EC.visibility_of_all_elements_located((locator_type, locator))
            )
        except TimeoutException:
            self.log.error(f"Elements not visible: {locator}")
            raise

    def wait_until_title_contains(self, title_substring: str, timeout: int = 20) -> bool:
        """
        Waits until the page title contains the given substring.
        """
        try:
            return WebDriverWait(self.driver, timeout).until(
                EC.title_contains(title_substring)
            )
        except TimeoutException:
            self.log.error(f"Title does not contain expected text: '{title_substring}'")
            raise

    def safe_click(self, locator_type, locator):
        element = self.wait_until_element_is_clickable(locator_type, locator)
        try:
            self.driver.execute_script("arguments[0].scrollIntoView(true);", element)
            element.click()
        except ElementClickInterceptedException:
            self.driver.execute_script("arguments[0].click();", element)

    def close_calendar_overlay(self):
        try:
            self.driver.find_element(By.TAG_NAME, "body").send_keys(Keys.ESCAPE)
            time.sleep(1)
        except Exception as e:
            self.log.warning(f"Could not close calendar with Escape: {e}")

    def ensure_sidebar_expanded(self, side_menu_locator, toggle_button_locator):
        wait = WebDriverWait(self.driver, 20)

        try:
            self.log.info("Ensuring sidebar is expanded before accessing menu items.")
            sidebar = wait.until(EC.presence_of_element_located(side_menu_locator))
            toggle = wait.until(EC.element_to_be_clickable(toggle_button_locator))

            for attempt in range(3):
                self.log.info(f"Attempt {attempt + 1} to expand sidebar.")
                if "mat-drawer-opened" in sidebar.get_attribute("class"):
                    self.log.info("Sidebar already expanded.")
                    return True

                try:
                    toggle.click()
                except Exception:
                    self.log.warning("Normal click failed. Trying JS click.")
                    self.driver.execute_script("arguments[0].click();", toggle)

                time.sleep(2)

                # Refresh sidebar reference after DOM update
                sidebar = self.driver.find_element(*side_menu_locator)
                if "mat-drawer-opened" in sidebar.get_attribute("class"):
                    self.log.info("Sidebar expanded successfully.")
                    return True
                else:
                    self.log.warning(f"Sidebar not expanded after attempt {attempt + 1}.")

            screenshot_name = f"sidebar_fail_{int(time.time())}.png"
            self.take_screenshot(screenshot_name)
            self.log.error(f"Sidebar did not expand. Screenshot saved to Screenshots/{screenshot_name}")
            return False

        except Exception as e:
            self.log.exception(f"Exception in ensure_sidebar_expanded: {str(e)}")
            return False

    def take_screenshot(self, screenshot_name):
        pass
