import os
from datetime import datetime, timezone
from pathlib import Path

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

from pages.login_page import LoginPage

_LOG_DIR = Path(__file__).resolve().parent / "logs"
_FAILURE_LOG = _LOG_DIR / "test_failures.log"
_SCREENSHOT_DIR = _LOG_DIR / "screenshots"


def _keep_browser_open_until_enter() -> bool:
    """If QA_KEEP_BROWSER_OPEN=1, prompt before quit (use `pytest -s` so stdin works). Otherwise quit immediately."""
    return os.environ.get("QA_KEEP_BROWSER_OPEN", "0").lower() in ("1", "true", "yes", "on")


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()
    setattr(item, "rep_" + rep.when, rep)

    if rep.when != "call" or not rep.failed:
        return

    chunks = [
        "=" * 72,
        f"FAILED  nodeid={item.nodeid}",
        f"time_utc={datetime.now(timezone.utc).isoformat()}",
        "",
        str(rep.longreprtext),
        "",
    ]

    driver = getattr(item, "funcargs", {}).get("driver")
    if driver is not None:
        try:
            chunks.append(f"current_url={driver.current_url}")
            _SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)
            safe_name = item.nodeid.replace("::", "__").replace("/", "_")
            path = _SCREENSHOT_DIR / f"{safe_name}.png"
            driver.save_screenshot(str(path))
            chunks.append(f"screenshot={path}")
        except Exception as exc:
            chunks.append(f"browser_capture_error={exc!r}")

    chunks.append("")

    _LOG_DIR.mkdir(parents=True, exist_ok=True)
    with open(_FAILURE_LOG, "a", encoding="utf-8") as log_file:
        log_file.write("\n".join(chunks) + "\n")


@pytest.fixture
def driver():
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))
    driver.maximize_window()
    yield driver
    if _keep_browser_open_until_enter():
        try:
            input(
                "\nBrowser left open — inspect the window, then press Enter here to quit the "
                "WebDriver session. Use `pytest -s` so this prompt works under pytest.\n"
            )
        except (EOFError, OSError):
            # Pytest captures stdin by default → OSError unless you run `pytest -s`.
            pass
    driver.quit()


@pytest.fixture
def logged_in_driver(driver):
    """Log in once, yield same browser for tests that need auth."""
    login = LoginPage(driver)
    login.open()
    login.enter_username(os.environ.get("TEST_LOGIN_USER", "ammar@recruiterflow.com"))
    login.enter_password(os.environ.get("TEST_LOGIN_PASSWORD", "Ammar103#"))
    login.click_login()
    assert login.is_logged_in(), "Login must succeed before creating a candidate"
    yield driver
