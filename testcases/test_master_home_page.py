from typing import Dict
import pytest
import allure

from pages.login_page import LoginPage
from utilities.utils import Utils

# Load test data
test_data = Utils.load_test_data("testdata.json")
expected_tiles = test_data.expected_tiles
# # Extract customer-fleet pairs from JSON
# pairs = [(item.customer_name, item.fleet_name) for item in test_data.customer_fleet_pairs]

# Extract all filter labels
filter_label = [f for f in test_data.filters]

# Extract custom date ranges as tuples
custom_dates = [(d.start_date, d.end_date) for d in test_data.custom_dates]
# Use the generic utility to prepare params
test_params = Utils.prepare_filter_test_params(filter_label, custom_dates)

@allure.feature("Master Portal Validations")
@pytest.mark.order(4)
class TestMasterPortalHomePage:
    portal_type = "master"

    log = Utils.custom_logger(__name__)

    @pytest.fixture(autouse=True)
    def class_setup(self, request):
        self.driver = request.cls.driver
        self.login_page = LoginPage(self.driver)

    @pytest.fixture
    def master_portal_page(self, master_credentials):
        """
        Fixture to log in to the master portal.
        """
        username = master_credentials["username"]
        password = master_credentials["password"]
        master_home_page = self.login_page.login_to_master_page(username, password)
        return master_home_page

    @allure.severity(allure.severity_level.CRITICAL)
    @allure.title("Validate Master Name is displayed correctly on Master Portal")
    def test_master_name_displayed(self, master_portal_page):

        with allure.step("Validate Master Name on Master Portal"):
            assert master_portal_page.validate_master_name(), "Master Name not found or displayed incorrectly"

    @allure.severity(allure.severity_level.CRITICAL)
    @allure.title("Validate that Actual Version matches the Expected Version on Master Portal")
    def test_compare_actual_version(self, master_portal_page, expected_version_master):
        """
            Ensure the actual version matches the expected version on the Master Portal.
        """
        # self.log.info(f"Running test_compare_actual_version for {customer_name}:{fleet_name}")

        with allure.step("Compare actual version with expected version on Master Portal"):
            assert master_portal_page.compare_master_version(expected_version_master), "Version mismatch on Master Portal"

    @allure.severity(allure.severity_level.CRITICAL)
    @allure.title("Verify all expected dashboard tiles are displayed")
    def test_master_dashboard_tiles_display(self, master_portal_page):
        """Ensure the Fleet Dashboard loads and all expected tiles are displayed correctly."""
        # self.log.info(f"Running test_dashboard_tiles_display for customer='{customer_name}', fleet='{fleet_name}'")

        with allure.step("Validate all expected dashboard tiles are displayed"):
            assert master_portal_page.verify_dashboard_tiles_displayed(expected_tiles), \
                f"Dashboard tiles are missing or incorrect. Expected: {expected_tiles}"

    @allure.severity(allure.severity_level.CRITICAL)
    @allure.title("Verify Date Filters including custom date range")
    @pytest.mark.parametrize("filter_label,start_date,end_date", test_params)
    def test_verify_date_filter(self, master_portal_page, filter_label, start_date, end_date):
        """
        ✅ Verify date filter functionality using JSON-defined filters and custom ranges.
        """
        with allure.step("Verify Master Portal page is loaded"):
            assert master_portal_page is not None, "Failed to navigate to Master Portal"

        with allure.step(f"Validate date filter: {filter_label}" + (f" ({start_date} - {end_date})" if start_date else "")):
            assert master_portal_page.verify_date_filter(filter_label, start_date, end_date), \
                f"Date filter verification failed for {filter_label}"


    @allure.severity(allure.severity_level.CRITICAL)
    @allure.title("Validate Master Portal Event Summary Card is displayed")
    def test_event_summary_card_displayed(self, master_portal_page):
        """
        ✅ Verify that the Master Portal Event Summary Card is present and visible.
        """
        # self.log.info(f"Checking Event Summary Card for {customer_name} / {fleet_name}")
        with allure.step("Validate Event Summary Card presence"):
            assert master_portal_page.validate_presence_of_event_summary_card(), \
                "Master Portal Event Summary Card not found or not visible."

    @allure.severity(allure.severity_level.CRITICAL)
    @allure.title("Validate Master Portal Event Trend Card is displayed")
    def test_event_trend_card_displayed(self, master_portal_page):
        """
        ✅ Verify that the Master Portal Event Trend Card is present and visible.
        """
        # self.log.info(f"Checking Event Trend Card for {customer_name} / {fleet_name}")


        with allure.step("Validate Event Trend Card presence"):
            assert master_portal_page.validate_presence_of_event_trend_card(), \
                "Master Portal Event Trend Card not found or not visible."
