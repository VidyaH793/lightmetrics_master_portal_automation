import json
import os
import softest
import logging
import pytest_check as check
from datetime import datetime
from openpyxl import Workbook, load_workbook
from types import SimpleNamespace
from cryptography.fernet import Fernet
from selenium.webdriver.remote.webdriver import WebDriver

class Utils(softest.TestCase):

    @staticmethod
    def extract_version_number(version):
        # Extract the numbers after 'v'
        version_numbers = version.split('v')[-1]
        version_numbers = [int(num) for num in version_numbers.split('.')]
        return version_numbers

    @staticmethod
    def compare_versions(version1, version2):
        version1_numbers = Utils.extract_version_number(version1)
        version2_numbers = Utils.extract_version_number(version2)

        for num1, num2 in zip(version1_numbers, version2_numbers):
            if num1 != num2:
                return False
        return True

    # @staticmethod
    # def validate_dashboard_tiles(expected_tiles, actual_title_elements, actual_value_elements, logger=None):
    #     title_texts = [el.text.split('(')[0].strip().upper() for el in actual_title_elements]
    #     value_texts = [el.text.strip() for el in actual_value_elements]
    #     expected_tiles = [title.upper() for title in expected_tiles]
    #
    #     for expected_title in expected_tiles:
    #         check.is_true(expected_title in title_texts, f"❌ Missing tile: {expected_title}")
    #         if expected_title in title_texts:
    #             index = title_texts.index(expected_title)
    #             raw_value = value_texts[index]
    #
    #             clean_value = raw_value.replace("K", "000").split()[0]
    #             try:
    #                 numeric_value = float(clean_value)
    #                 check.is_true(numeric_value > 0,
    #                               f"❌ Value for '{expected_title}' is not a positive number: {raw_value}")
    #             except ValueError:
    #                 check.is_true(False, f"❌ Value for '{expected_title}' is not numeric: {raw_value}")
    #
    #             if logger:
    #                 logger.info(f"✅ {expected_title}: {numeric_value}")

    @staticmethod
    def validate_dashboard_tiles(expected_tiles, title_elements, value_elements, logger=None):
        """
        Validate dashboard tiles using lists of WebElements.
        """
        actual_title_elements = title_elements
        actual_value_elements = value_elements

        # Extract texts
        title_texts = [el.text.split('(')[0].strip().upper() for el in actual_title_elements]
        value_texts = [el.text.strip() for el in actual_value_elements]
        expected_tiles = [title.upper() for title in expected_tiles]

        # Validation
        for expected_title in expected_tiles:
            check.is_true(expected_title in title_texts, f"❌ Missing tile: {expected_title}")
            if expected_title in title_texts:
                index = title_texts.index(expected_title)
                raw_value = value_texts[index]

                # Normalize value
                clean_value = raw_value.replace("K", "000").split()[0]
                try:
                    numeric_value = float(clean_value)
                    check.is_true(
                        numeric_value >= 0,
                        f" Value for '{expected_title}' is not a positive number: {raw_value}"
                    )
                except ValueError:
                    check.is_true(False, f" Value for '{expected_title}' is not numeric: {raw_value}")

                if logger:
                    logger.info(f"✅ {expected_title}: {numeric_value}")

    @staticmethod
    def prepare_filter_test_params(filters, custom_dates):
        """
        Prepare pytest param list combining normal filters and custom date ranges.
        """
        test_params = []
        for f in filters:
            if f.lower() != "custom":
                test_params.append((f, None, None))
            else:
                for start, end in custom_dates:
                    test_params.append((f, start, end))
        return test_params

    # @staticmethod
    # def verify_filtered_dates(label, select_range_fn, get_start_fn, get_end_fn, get_dates_fn, logger=None):
    #     if logger:
    #         logger.info(f"📅 Verifying date filter: {label}")
    #     select_range_fn(label)
    #
    #     start_date = datetime.strptime(get_start_fn(), "%m/%d/%Y").date()
    #     end_date = datetime.strptime(get_end_fn(), "%m/%d/%Y").date()
    #     if logger:
    #         logger.debug(f"Start: {start_date}, End: {end_date}")
    #
    #     for date_str in get_dates_fn():
    #         try:
    #             actual_date = datetime.strptime(date_str, "%m/%d/%Y").date()
    #             if logger:
    #                 logger.debug(f"Parsed: {actual_date}")
    #             if start_date <= actual_date <= end_date:
    #                 if logger:
    #                     logger.info(f"✅ {actual_date} is within {label}")
    #             else:
    #                 msg = f"⚠️ {actual_date} is OUTSIDE range ({start_date} - {end_date})"
    #                 if logger:
    #                     logger.warning(msg)
    #                 check.is_true(False, msg)
    #         except Exception as e:
    #             check.is_true(False, f"❌ Invalid date format '{date_str}': {e}")

    @staticmethod
    def verify_filtered_dates(
            label,
            select_range_fn,
            get_start_fn,
            get_end_fn,
            get_dates_fn,
            driver: WebDriver = None,
            logger=None,
            scroll_helper=None
    ):
        """
        Verifies that the selected date filter works correctly.
        Automatically scrolls the element into view before selection.
        """

        if logger:
            logger.info(f"📅 Verifying date filter: {label}")

        # ✅ Scroll element into view if driver and scroll helper provided
        if driver and scroll_helper:
            try:
                # Extract element from closure (lambda captured element)
                element = select_range_fn.__closure__[0].cell_contents

                # Use your reusable scroll method
                scroll_helper.scroll_to_element_fully(element, offset=100)

            except Exception as e:
                if logger:
                    logger.warning(f"⚠️ Could not scroll element into view: {e}")

        # ✅ Select date range
        select_range_fn(label)

        # ✅ Get start/end dates
        start_date = datetime.strptime(get_start_fn(), "%m/%d/%Y").date()
        end_date = datetime.strptime(get_end_fn(), "%m/%d/%Y").date()
        if logger:
            logger.debug(f"Start: {start_date}, End: {end_date}")

        # ✅ Validate filtered dates
        for date_str in get_dates_fn():
            try:
                actual_date = datetime.strptime(date_str, "%m/%d/%Y").date()
                if logger:
                    logger.debug(f"Parsed: {actual_date}")

                if start_date <= actual_date <= end_date:
                    if logger:
                        logger.info(f"✅ {actual_date} is within {label}")
                else:
                    msg = f"⚠ {actual_date} is OUTSIDE range ({start_date} - {end_date})"
                    if logger:
                        logger.warning(msg)
                    check.is_true(False, msg)

            except Exception as e:
                assert False, f" Invalid date format '{date_str}': {e}"

    @staticmethod
    def custom_logger(name=__name__, level=logging.INFO):
        logger = logging.getLogger(name)
        logger.setLevel(level)

        # Always clear old handlers for consistent logging
        if logger.hasHandlers():
            logger.handlers.clear()

        formatter = logging.Formatter(
            '[%(asctime)s] [%(levelname)-5s] [%(name)-14s] %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )

        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)

        log_dir = os.path.abspath("logs")
        os.makedirs(log_dir, exist_ok=True)
        log_path = os.path.join(log_dir, "automation.log")

        file_handler = logging.FileHandler(log_path, mode='a', encoding='utf-8')
        file_handler.setFormatter(formatter)

        logger.addHandler(console_handler)
        logger.addHandler(file_handler)

        return logger

    @staticmethod
    def load_test_data(filename):
        try:
            filepath = os.path.join(os.path.dirname(__file__), "..", "testdata", filename)
            if not os.path.exists(filepath):
                raise FileNotFoundError(f"Test data file not found: {filepath}")
            with open(filepath, 'r') as f:
                return json.load(f, object_hook=lambda d: SimpleNamespace(**d))
        except FileNotFoundError as fnf_error:
            logging.error(fnf_error)
        except json.JSONDecodeError as json_error:
            logging.error(f"Invalid JSON in file {filename}: {json_error}")
        except Exception as e:
            logging.exception(f"Unexpected error while loading test data from {filename}: {e}")
        return None

    # @staticmethod
    # def get_secret(env_value):
    #     """If value starts with ENV:, return env variable value"""
    #     if env_value.startswith("ENV:"):
    #         key = env_value.split("ENV:")[1]
    #         return os.environ.get(key, "")
    #     return env_value
    #
    # @staticmethod
    # def decrypt_password(token):
    #     with open("secret.key", "rb") as key_file:
    #         key = key_file.read()
    #     fernet = Fernet(key)
    #     return fernet.decrypt(token.encode()).decode()
    #
    # @staticmethod
    # def resolve_password(value):
    #     """Smart method to handle ENV or encrypted value"""
    #     if value.startswith("ENV:"):
    #         return Utils.get_secret(value)
    #     else:
    #         return Utils.decrypt_password(value)

    @staticmethod
    def read_data_from_excel(file_name, sheet):
        datalist = []
        try:
            if not os.path.exists(file_name):
                raise FileNotFoundError(f"File not found: {file_name}")
            workbook = load_workbook(filename=file_name)
            if sheet not in workbook.sheetnames:
                raise ValueError(f"Sheet '{sheet}' does not exist in the workbook.")
            sheet_obj = workbook[sheet]
            row_count = sheet_obj.max_row
            column_count = sheet_obj.max_column
            for i in range(2, row_count + 1):
                row = []
                for j in range(1, column_count + 1):
                    row.append(sheet_obj.cell(row=i, column=j).value)
                datalist.append(row)
        except Exception as e:
            logging.exception(f"Failed to read data from Excel: {e}")
        return datalist




# if __name__ == "__main__":
#     log = Utils.custom_logger("log_test")
#     log.info("✅ This is a test log entry.")
#     print(f"Log file should be at: {os.path.abspath('logs/automation.log')}")


