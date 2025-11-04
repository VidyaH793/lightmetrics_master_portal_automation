# ================== Standard Library ==================
import os
import re
import time
import shutil
import stat
import html
import tempfile
import json
import logging
from datetime import datetime

# ================== Third-Party ==================
import pytest
from pytest_html import extras
from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.firefox.service import Service as FirefoxService
from selenium.webdriver.ie.service import Service as IEService
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait

# WebDriver Managers
from webdriver_manager.chrome import ChromeDriverManager
from webdriver_manager.firefox import GeckoDriverManager
from webdriver_manager.microsoft import IEDriverManager

# ✅ Credentials loader
from utilities.config import load_credentials

# ------------------- REPORTS DIR SETUP -------------------
REPORTS_DIR = "Reports"
SCREENSHOT_DIR = os.path.join(REPORTS_DIR, "screenshots")

# Ensure screenshot dir exists at start
os.makedirs(SCREENSHOT_DIR, exist_ok=True)

# ------------------- Logging Setup -------------------
logger = logging.getLogger("LM")
logger.setLevel(logging.INFO)

console_handler = logging.StreamHandler()
console_handler.setLevel(logging.INFO)

formatter = logging.Formatter('[%(asctime)s] [%(levelname)s] %(message)s')
console_handler.setFormatter(formatter)

if not logger.handlers:
    logger.addHandler(console_handler)

logging.getLogger("WDM").setLevel(logging.WARNING)
logging.getLogger("urllib3").setLevel(logging.WARNING)

logger.info("Application logs are working!")
logger.error("This is an error log!")

# ------------------- Metadata Key Safe Import -------------------
metadata_key = None
try:
    from pytest_metadata import metadata_key
except ImportError:
    pass

# Global driver reference
driver = None

# ------------------- CLI OPTIONS -------------------
def pytest_addoption(parser):
    parser.addoption("--browser", action="store", default="chrome", help="Browser to use (default: chrome)")
    parser.addoption("--env", action="store", default="QA", help="Environment: QA, BETA or PROD")
    parser.addoption("--username", action="store", default=None, help="App username (overrides credentials.json)")
    parser.addoption("--password", action="store", default=None, help="App password (overrides credentials.json)")
    parser.addoption("--customer_name", action="store", default=None, help="Customer name to run tests for")
    parser.addoption("--customers", action="store", default="[]", help="List of customers in JSON format, e.g. '[{\"customer_name\":\"lmqatesting2\"}]'")
    parser.addoption("--expected_version_master", action="store", default="", help="Expected Master Portal version (e.g. v5.27.1)")

# ------------------- ENVIRONMENT FIXTURES -------------------
@pytest.fixture(scope="session")
def env(request):
    return request.config.getoption("--env")

@pytest.fixture(scope="class", autouse=True)
def browser(request):
    return request.config.getoption("--browser")

@pytest.fixture(scope="class", autouse=True)
def url(request, env):
    if not hasattr(request.cls, "portal_type"):
        raise ValueError(f"Test class {request.cls.__name__} must define 'portal_type' attribute ('admin' or 'master')")

    portal_type = request.cls.portal_type.lower()
    env = env.upper()

    if portal_type == "admin":
        if env == "QA":
            return "https://admin-qa.lightmetrics.co/"
        elif env == "BETA":
            return "https://admin-beta.lightmetrics.co/"
        elif env == "PROD":
            return "https://admin.lightmetrics.co/"
        else:
            raise ValueError(f"Unsupported environment: {env}")
    elif portal_type == "master":
        if env == "QA":
            return "https://master-qa.lightmetrics.co/custom-login"
        elif env == "BETA":
            return "https://master-beta.lightmetrics.co/custom-login"
        elif env == "PROD":
            return "https://master.lightmetrics.co/custom-login"
        else:
            raise ValueError(f"Unsupported environment: {env}")
    else:
        raise ValueError(f"Unsupported portal_type: {portal_type}")

# ------------------- CREDENTIALS FIXTURE -------------------
@pytest.fixture(scope="session")
def admin_credentials(request):
    cli_username = request.config.getoption("--username")
    cli_password = request.config.getoption("--password")
    creds = load_credentials(cli_username, cli_password)
    return creds["admin"]

@pytest.fixture(scope="session")
def master_credentials(request):
    creds = load_credentials()
    return creds["master"]

# ------------------- EXPECTED VERSION FIXTURES -------------------
@pytest.fixture(scope="session")
def expected_version_master(request):
    val = request.config.getoption("--expected_version_master")
    return val if val else None

# ------------------- CUSTOMERS PARSING -------------------
def parse_customers(raw_input):
    if not raw_input:
        return []

    s = str(raw_input).strip()
    if s.startswith("$'") and s.endswith("'"):
        s = s[2:-1]
    if (s.startswith("'") and s.endswith("'")) or (s.startswith('"') and s.endswith('"')):
        s = s[1:-1]

    s = s.replace("\\r\\n", "\n").replace("\\n", "\n").replace("\\r", "\n")

    try:
        data = json.loads(s)
        if isinstance(data, list):
            result = []
            for item in data:
                if isinstance(item, dict) and "customer_name" in item:
                    result.append(str(item["customer_name"]).strip())
                elif isinstance(item, str):
                    result.append(item.strip())
            if result:
                return result
    except Exception:
        pass

    parts = [c.strip() for c in re.split(r'[\n,;]+', s) if c.strip()]
    return parts

# ------------------- CUSTOMERS FIXTURE -------------------
@pytest.fixture(scope="session")
def customers(request):
    raw_customers = request.config.getoption("--customers")
    if not raw_customers:
        return []
    return parse_customers(raw_customers)

# ------------------- DYNAMIC PARAMETERIZATION -------------------
def pytest_generate_tests(metafunc):
    raw_customers = metafunc.config.getoption("--customers")
    if "customer_name" in metafunc.fixturenames:
        customers = parse_customers(raw_customers)
        if not customers:
            pytest.skip("No valid customers provided")
        metafunc.parametrize("customer_name", customers, scope="class")

# ------------------- DRIVER SETUP -------------------
@pytest.fixture(autouse=True)
def setup(request, browser, url):
    global driver
    is_jenkins = "JENKINS_HOME" in os.environ

    if browser == "chrome":
        options = Options()
        if is_jenkins:
            options.add_argument("--headless=new")
            options.add_argument("--no-sandbox")
            options.add_argument("--disable-dev-shm-usage")
            options.add_argument("--disable-gpu")
            options.add_argument("--window-size=1920,1080")
            options.add_argument("--incognito")
            options.add_argument("--disable-extensions")
            options.add_argument("--disable-popup-blocking")
            options.add_argument("--remote-allow-origins=*")
        else:
            options.add_argument("--start-maximized")
            options.add_argument("--disable-cache")
            options.add_argument("--disable-application-cache")
            options.add_argument("--disk-cache-size=0")
            options.add_argument("--incognito")
            temp_profile_path = tempfile.mkdtemp()
            options.add_argument(f"--user-data-dir={temp_profile_path}")

        driver_path = ChromeDriverManager().install()
        service = ChromeService(driver_path)
        service.log_path = os.devnull
        driver = webdriver.Chrome(service=service, options=options)

    elif browser == "firefox":
        driver = webdriver.Firefox(service=FirefoxService(GeckoDriverManager().install()))
    elif browser == "edge":
        driver = webdriver.Ie(service=IEService(IEDriverManager().install()))

    try:
        driver.delete_all_cookies()
        driver.execute_script("window.localStorage.clear();")
        driver.execute_script("window.sessionStorage.clear();")
    except Exception:
        pass

    if hasattr(request.cls, "url"):
        driver.get(request.cls.url)
    else:
        driver.get(url)

    if not is_jenkins:
        try:
            driver.maximize_window()
        except Exception:
            pass

    WebDriverWait(driver, 30).until(lambda d: d.execute_script("return document.readyState") == "complete")

    request.cls.driver = driver
    yield
    if driver:
        driver.quit()

# ------------------- CLEAR PREVIOUS SCREENSHOTS -------------------
@pytest.fixture(scope="session", autouse=True)
def clear_screenshots():
    if os.path.exists(SCREENSHOT_DIR):
        shutil.rmtree(SCREENSHOT_DIR)
    os.makedirs(SCREENSHOT_DIR, exist_ok=True)
    yield

# ------------------- CAPTURE SCREENSHOTS ON FAILURE -------------------
@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()

    if report.failed:
        global driver
        os.makedirs(SCREENSHOT_DIR, exist_ok=True)
        test_name = item.name
        timestamp = str(int(time.time()))
        file_name = f"{test_name}_{timestamp}.png"
        file_path = os.path.join(SCREENSHOT_DIR, file_name)

        if driver:
            try:
                driver.save_screenshot(file_path)
                logger.info(f"📸 Screenshot saved at: {file_path}")

                extra = getattr(report, "extra", [])
                relative_path = os.path.relpath(
                    file_path,
                    start=os.path.dirname(os.path.abspath(os.path.join(REPORTS_DIR, "report.html")))
                )
                html_snippet = (
                    f'<div><img src="{relative_path.replace(os.sep, "/")}" '
                    f'alt="screenshot" style="width:400px;height:300px;" '
                    f'onclick="window.open(this.src)" align="right"/></div>'
                )
                extra.append(extras.html(html_snippet))
                report.extra = extra
            except Exception as e:
                logger.warning(f"Screenshot capture failed: {e}")
        else:
            logger.warning(f"No driver instance for {report.nodeid}")

# ------------------- TEST BANNERS -------------------
@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_protocol(item, nextitem):
    print("="*20 + " START TEST " + "="*20)
    print(f"🚀 {item.name}")
    yield
    print(f"✅ Finished {item.name}")
    print("="*20 + " END TEST " + "="*20)
    print()

# ------------------- HTML REPORT CUSTOMIZATION -------------------
def pytest_html_results_table_row(report, cells):
    test_name = report.nodeid.split("::")[-1]
    doc = getattr(getattr(report, "_obj", None), "__doc__", "")
    cells[1] = html.escape(f"{test_name} - {doc}" if doc else test_name)

# ------------------- METADATA & REPORT TITLE -------------------
def pytest_configure(config):
    meta = {
        "Project Name": "LightMetrics Master Portal Regression",
        "Tester": "Vidya",
        "Branch": os.getenv("BRANCH_NAME", "master"),
        "Environment": config.getoption("--env"),
        "Commit": os.getenv("GIT_COMMIT", ""),
        "Build URL": os.getenv("BUILD_URL", "N/A"),
        "Execution Time": datetime.now().strftime("%d-%b-%Y %H:%M:%S"),
    }

    master_cli = config.getoption("--expected_version_master", "")
    fleet_cli = config.getoption("--expected_version_fleet", "")

    if master_cli:
        meta["Expected Master Version"] = master_cli
    if fleet_cli:
        meta["Expected Fleet Version"] = fleet_cli

    if metadata_key and hasattr(config, "stash"):
        config.stash[metadata_key].update(meta)
    elif hasattr(config, "_metadata"):
        config._metadata.update(meta)

@pytest.hookimpl(optionalhook=True)
def pytest_html_report_title(report):
    report.title = "LightMetrics Master Portal Regression Report"
