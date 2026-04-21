from urllib.parse import urlparse

from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


class CandidatePage:
    """Create a candidate after login — click Add candidate in header, then fill the form."""

    _TIMEOUT_S = 10

    ADD_CANDIDATE_BUTTON = (
        By.XPATH,
        '//*[@id="root"]/div/header/ul/li[2]/div[1]/button',
    )

    # Form fields under #main-content-wrapper-id (first / last are your XPaths).
    FIRST_NAME = (
        By.XPATH,
        '//*[@id="main-content-wrapper-id"]/div/div[1]/div/div/div[1]/div/div[1]/ul/li[1]/div/div[1]/input',
    )
    LAST_NAME = (
        By.XPATH,
        '//*[@id="main-content-wrapper-id"]/div/div[1]/div/div/div[1]/div/div[1]/ul/li[1]/div/div[2]/input',
    )
    # Email is below first/last (not li[1]/div[3]). Prefer placeholder "e.g. ...@...", then li[2], then type=email.
    EMAIL = (
        By.XPATH,
        '//*[@id="main-content-wrapper-id"]//input[contains(@placeholder, "@")]'
        ' | //*[@id="main-content-wrapper-id"]/div/div[1]/div/div/div[1]/div/div[1]/ul/li[2]/div/div[1]/input'
        ' | //*[@id="main-content-wrapper-id"]//input[@type="email"]',
    )

    SUBMIT = (
        By.XPATH,
        '//*[@id="main-content-wrapper-id"]/div/div[2]/div/button[1]',
    )

    def __init__(self, driver):
        self.driver = driver

    def open_new_candidate_form(self) -> None:
        """Click Add candidate in the header, then wait for the form."""
        add_btn = WebDriverWait(self.driver, self._TIMEOUT_S).until(
            EC.element_to_be_clickable(self.ADD_CANDIDATE_BUTTON),
            message=(
                "Add candidate button not found or not clickable. "
                "Check ADD_CANDIDATE_BUTTON xpath in pages/candidate_page.py."
            ),
        )
        add_btn.click()
        # Prefer visible + clickable so slow modals / animations are covered.
        WebDriverWait(self.driver, self._TIMEOUT_S).until(
            EC.element_to_be_clickable(self.FIRST_NAME),
            message=(
                "First name field not visible/clickable after Add candidate. "
                "Inspect #main-content-wrapper-id and FIRST_NAME in pages/candidate_page.py."
            ),
        )

    def enter_first_name(self, value: str) -> None:
        el = self.driver.find_element(*self.FIRST_NAME)
        el.clear()
        el.send_keys(value)

    def enter_last_name(self, value: str) -> None:
        el = self.driver.find_element(*self.LAST_NAME)
        el.clear()
        el.send_keys(value)

    def enter_email(self, value: str) -> None:
        el = WebDriverWait(self.driver, self._TIMEOUT_S).until(
            EC.element_to_be_clickable(self.EMAIL)
        )
        el.clear()
        el.send_keys(value)

    def submit(self) -> None:
        btn = WebDriverWait(self.driver, self._TIMEOUT_S).until(
            EC.element_to_be_clickable(self.SUBMIT)
        )
        btn.click()

    def create_candidate(self, first_name: str, last_name: str, email: str) -> None:
        """Open Add candidate, fill minimal fields, submit."""
        self.open_new_candidate_form()
        self.enter_first_name(first_name)
        self.enter_last_name(last_name)
        self.enter_email(email)
        self.submit()

    def is_create_successful(self) -> bool:
        """True if a success signal appears or URL changes — tune XPaths to your app after save."""
        try:
            WebDriverWait(self.driver, self._TIMEOUT_S).until(
                lambda d: bool(
                    d.find_elements(
                        By.XPATH,
                        "//*[contains(translate(normalize-space(.), 'SUCCESS', 'success'), 'success')]",
                    )
                )
                or bool(
                    d.find_elements(
                        By.XPATH,
                        "//*[contains(translate(normalize-space(.), 'CREATED', 'created'), 'created')]",
                    )
                )
                or "candidate" in urlparse(d.current_url).path.lower()
            )
            return True
        except TimeoutException:
            return False
