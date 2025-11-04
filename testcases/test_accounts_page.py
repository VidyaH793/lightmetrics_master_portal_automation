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

@allure.feature("Master Portal Accounts")
@pytest.mark.order(5)
class TestAccountsPage:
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
    @allure.title("Validate Accounts page loaded in Master Portal")
    def test_accounts_page_loaded(self, master_portal_page):
        with allure.step("Navigate to Accounts page in Master Portal"):
            # Navigate to Accounts tab and get AccountsPage object
            accounts_page = master_portal_page.navigate_to_accounts_tab()

        with allure.step("Validate Accounts page loaded in Master Portal"):
            assert accounts_page.is_accounts_page_loaded('/accounts'), "Accounts Page not loaded in master portal"

    @allure.severity(allure.severity_level.CRITICAL)
    @allure.title("Validate search functionality")
    def test_search_functionality(self, master_portal_page):
        with allure.step("Navigate to Accounts page in Master Portal"):
            # Navigate to Accounts tab and get AccountsPage object
            accounts_page = master_portal_page.navigate_to_accounts_tab()

        with allure.step("Validate Search Functionality"):
            assert accounts_page.search_fleet_account(), "Search is not working as Expected in master portal"

    @allure.severity(allure.severity_level.CRITICAL)
    @allure.title("Create new fleet Account")
    def test_creating_new_account(self, master_portal_page):
        with allure.step("Navigate to Accounts page in Master Portal"):
            # Navigate to Accounts tab and get AccountsPage object
            accounts_page = master_portal_page.navigate_to_accounts_tab()

        with allure.step("Validate creation of new fleet Account"):
            assert accounts_page.create_new_fleet_account(), "Not able to create new fleet account in master portal"

    @allure.severity(allure.severity_level.CRITICAL)
    @allure.title("Edit fleet Account")
    def test_edit_fleet_account(self, master_portal_page):
        with allure.step("Navigate to Accounts page in Master Portal"):
            # Navigate to Accounts tab and get AccountsPage object
            accounts_page = master_portal_page.navigate_to_accounts_tab()

        with allure.step("Validate edit functionality of fleet Account"):
            assert accounts_page.edit_fleet_account(), "Not able to edit fleet account in master portal"

    @allure.severity(allure.severity_level.CRITICAL)
    @allure.title("Pagination of Accounts page")
    def test_accounts_page_pagination(self, master_portal_page):
        with allure.step("Navigate to Accounts page in Master Portal"):
            # Navigate to Accounts tab and get AccountsPage object
            accounts_page = master_portal_page.navigate_to_accounts_tab()

        with allure.step("Validate Pagination on Configurations Page"):
            assert accounts_page.handle_pagination_on_accounts_page(), "Not able to verify pagination on accounts page in master portal"
