import pytest
import allure
from pages.login_page import LoginPage
from utilities.utils import Utils
from typing import Dict

# Load test data
test_data = Utils.load_test_data("testdata.json")

# Create list of tuples (customer_name, fleet_name) for parametrize
# pairs = [(item.customer_name, item.fleet_name) for item in test_data.customer_fleet_pairs]

@allure.feature("Admin Page Validations")
# @pytest.mark.parametrize("customer_name,fleet_name", pairs)
@pytest.mark.order(3)
class TestAdminPage:
    portal_type = "admin"

    log = Utils.custom_logger(__name__)

    @pytest.fixture(autouse=True)
    def class_setup(self, request, url):  # <-- inject url fixture
        self.driver = request.cls.driver
        self.url = url  # <-- save dynamic URL
        self.login_page = LoginPage(self.driver)

    @pytest.fixture
    def admin_page_setup(self, admin_credentials: Dict[str, str]):
        username = admin_credentials["username"]
        password = admin_credentials["password"]
        admin_page = self.login_page.login_to_admin_page(username, password)
        return admin_page

    @allure.severity(allure.severity_level.CRITICAL)
    @allure.title("Login to Admin Portal and validate Admin Page title is displayed")
    def test_login_and_verify_admin_page(self, admin_page_setup, customer_name):
        """Verify that the Admin Page title is correct after login."""
        self.log.info(f"Running test_login_and_verify_admin_page for customer='{customer_name}'")
        with allure.step("Verify Admin Page title is displayed correctly"):
            assert admin_page_setup.verify_admin_page_title(), "Admin Page title verification failed"

    @allure.severity(allure.severity_level.CRITICAL)
    @allure.title("Validate navigation to Master Portal from Admin Portal")
    def test_navigate_to_master_portal(self, admin_page_setup, customer_name):
        """Ensure the user can successfully navigate from the Admin Portal to the Master Portal."""
        self.log.info(f"Running test_navigate_to_master_portal for customer='{customer_name}'")
        with allure.step("Navigate from Admin Portal to Master Portal"):
            master_portal_page = admin_page_setup.navigate_to_master_portal(customer_name)
            assert master_portal_page is not None, "Failed to navigate to Master Portal"

        with allure.step("Validate Master Portal page loads correctly"):
            assert master_portal_page.is_master_portal_loaded(), "Master Portal did not load correctly"


