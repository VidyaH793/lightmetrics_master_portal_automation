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

@allure.feature("Master Portal Configurations")
@pytest.mark.order(6)
class TestConfigurationsPage:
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
    @allure.title("Validate Configurations page loaded in Master Portal")
    def test_configurations_page_loaded(self, master_portal_page):
        with allure.step("Navigate to Configurations page in Master Portal"):
            configurations_page = master_portal_page.navigate_to_configurations_tab()

        with allure.step("Validate Configurations page loaded in Master Portal"):
            assert configurations_page.is_configurations_page_loaded('/configurations'), "Configurations Page not loaded in master portal"

    @allure.severity(allure.severity_level.CRITICAL)
    @allure.title("Pagination of Configurations page")
    def test_configurations_page_pagination(self, master_portal_page):
        with allure.step("Navigate to Configurations page in Master Portal"):
            configurations_page = master_portal_page.navigate_to_configurations_tab()

        with allure.step("Validate Pagination on Configurations Page"):
            assert configurations_page.handle_pagination_on_config_page(), "Not able to verify pagination on Configurations page in master portal"

    @allure.severity(allure.severity_level.CRITICAL)
    @allure.title("Add new custom Event on Configurations page")
    def test_to_add_new_custom_event(self, master_portal_page):
        with allure.step("Navigate to Configurations page in Master Portal"):
            configurations_page = master_portal_page.navigate_to_configurations_tab()

        with allure.step("Validate Add new custom event functionality on Configurations Page"):
            assert configurations_page.validate_add_new_event(), "Not able to add new custom event on Configurations page in master portal"

    @allure.severity(allure.severity_level.CRITICAL)
    @allure.title("Edit existing custom Event on Configurations page")
    def test_to_edit_custom_event(self, master_portal_page):
        with allure.step("Navigate to Configurations page in Master Portal"):
            configurations_page = master_portal_page.navigate_to_configurations_tab()

        with allure.step("Validate edit custom event functionality on Configurations Page"):
            assert configurations_page.validate_edit_custom_event(), "Not able to edit existing custom event on Configurations page in master portal"
