from typing import Dict
import allure
import pytest
from pages.login_page import LoginPage
from utilities.utils import Utils

# ---------------- Admin Login Tests ----------------
@allure.feature("Admin Login")
@pytest.mark.order(1)
class TestAdminLogin:
    portal_type = "admin"  # Required for URL fixture
    log = Utils.custom_logger(__name__)

    @pytest.fixture(autouse=True)
    def class_setup(self, request):
        """Set up driver and login page"""
        self.driver = request.cls.driver
        self.login_page = LoginPage(self.driver)

    @allure.severity(allure.severity_level.CRITICAL)
    @allure.title("Validate Admin login functionality")
    def test_admin_login(self, admin_credentials: Dict[str, str], customer_name):
        username = admin_credentials["username"]
        password = admin_credentials["password"]

        admin_page = self.login_page.login_to_admin_page(username, password)

        # Navigate to master portal from Admin if needed
        master_home_page = admin_page.navigate_to_master_portal(customer_name)
        return master_home_page

# ---------------- Master Portal Login Tests ----------------
@allure.feature("Master Login")
@pytest.mark.order(2)
class TestMasterLogin:
    portal_type = "master"  # Required for URL fixture
    log = Utils.custom_logger(__name__)

    @pytest.fixture(autouse=True)
    def class_setup(self, request):
        """Set up driver and login page"""
        self.driver = request.cls.driver
        self.login_page = LoginPage(self.driver)

    @allure.severity(allure.severity_level.CRITICAL)
    @allure.title("Validate Master portal login functionality")
    def test_master_portal_login(self, master_credentials):
        username = master_credentials["username"]
        password = master_credentials["password"]

        master_home_page = self.login_page.login_to_master_page(username, password)
        return master_home_page