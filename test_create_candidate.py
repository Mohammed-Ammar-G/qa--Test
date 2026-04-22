import os
import time

import pytest

from pages.candidate_page import CandidatePage
from pages.login_page import LoginPage


@pytest.fixture
def logged_in_driver(driver):
    """Log in once, yield same browser for the test."""
    login = LoginPage(driver)
    login.open()
    login.enter_username(os.environ.get("TEST_LOGIN_USER", "ammar@recruiterflow.com"))
    login.enter_password(os.environ.get("TEST_LOGIN_PASSWORD", "Ammar103#"))
    login.click_login()
    assert login.is_logged_in(), "Login must succeed before creating a candidate"
    yield driver


def test_create_candidate(logged_in_driver):
    candidates = CandidatePage(logged_in_driver)
    suffix = str(int(time.time()))
    candidates.create_candidate(
        first_name="Auto",
        last_name=f"Test{suffix}",
        email=f"candidate_{suffix}@example.com",
    )
    assert candidates.is_create_successful()
