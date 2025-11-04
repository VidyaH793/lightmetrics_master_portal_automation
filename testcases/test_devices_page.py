from typing import Dict
import pytest
import allure

from pages import accounts_page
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

@allure.feature("Master Portal Devices")
@pytest.mark.order(6)
class TestDevicesPage:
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
    @allure.title("Validate Devices page loaded in Master Portal")
    def test_devices_page_loaded(self, master_portal_page):
        with allure.step("Navigate to Devices page in Master Portal"):
            devices_page = master_portal_page.navigate_to_devices_tab()

        with allure.step("Validate Devices page loaded in Master Portal"):
            assert devices_page.is_devices_page_loaded('/devices'), "Devices Page not loaded in master portal"

    @allure.severity(allure.severity_level.CRITICAL)
    @allure.title("Validate Devices Dashboard Metrics")
    def test_devices_dashboard_metrics(self, master_portal_page):
        with allure.step("Navigate to Devices page in Master Portal"):
            devices_page = master_portal_page.navigate_to_devices_tab()

        with allure.step("Validate Total Devices count is visible and numeric"):
            assert devices_page.validate_dashboard_metric("Total Devices", fleet_name="demo-account"), "Failed to validate Total Devices metric"

