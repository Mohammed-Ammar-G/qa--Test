from urllib.parse import urlparse

from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


class LoginPage:
    """Login flow for http://localhost:5000/candidate — adjust SIGN_IN and is_logged_in() if needed."""

    URL = "http://localhost:5000/candidate"
    _TIMEOUT_S = 10

    # Landing page control before the login form (not the same as FORM_SIGN_IN submit).
    SIGN_IN = (
        By.XPATH,
        "//*[self::a or self::button][contains(translate(normalize-space(.), "
        "'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'sign in')]",
    )

    EMAIL_INPUT = (
        By.XPATH,
        '//*[@id="root"]/div/div/main/div/div[1]/section/form/div[1]/div[1]/div/div/input',
    )
    PASSWORD_INPUT = (
        By.XPATH,
        '//*[@id="root"]/div/div/main/div/div[1]/section/form/div[1]/div[2]/div/div/input',
    )
    FORM_SIGN_IN = (
        By.XPATH,
        '//*[@id="root"]/div/div/main/div/div[1]/section/form/div[2]/button',
    )

    # Optional multi-login / session warning (short wait; no-op if absent). Tweak xpath to your DOM.
    _MULTI_LOGIN_POPUP_WAIT_S = 3
    MULTI_LOGIN_POPUP = (
        By.XPATH,
        "//*[@id='multi_login_popup' or @data-testid='multi_login_popup' or @data-testid='multi-login-popup']"
        " | (//*[@role='dialog' or @role='alertdialog'])"
        "[.//*[self::a or self::button]"
        "[contains(translate(normalize-space(.), 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'proceed')]]",
    )
    _PROCEED_IN_POPUP_XPATH = (
        ".//*[self::a or self::button]"
        "[contains(translate(normalize-space(.), 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'proceed')]"
    )

    def __init__(self, driver):
        self.driver = driver

    def open(self):
        self.driver.get(self.URL)
        sign_in = WebDriverWait(self.driver, self._TIMEOUT_S).until(
            EC.element_to_be_clickable(self.SIGN_IN),
            message=(
                f"No clickable Sign in control within {self._TIMEOUT_S}s at {self.URL}. "
                "Set LoginPage.SIGN_IN in pages/login_page.py to match your button or link."
            ),
        )
        sign_in.click()
        WebDriverWait(self.driver, self._TIMEOUT_S).until(
            EC.presence_of_element_located(self.EMAIL_INPUT),
            message=(
                f"Email input not found within {self._TIMEOUT_S}s after landing Sign in at {self.URL}. "
                "Check EMAIL_INPUT xpath and that the form opens."
            ),
        )

    def enter_username(self, username):
        self.driver.find_element(*self.EMAIL_INPUT).send_keys(username)

    def enter_password(self, password):
        self.driver.find_element(*self.PASSWORD_INPUT).send_keys(password)

    def click_login(self):
        submit = WebDriverWait(self.driver, self._TIMEOUT_S).until(
            EC.element_to_be_clickable(self.FORM_SIGN_IN)
        )
        submit.click()
        self.dismiss_multi_login_popup_if_present()

    def dismiss_multi_login_popup_if_present(self) -> None:
        """If the multi-login popup appears within a short window, click Proceed; otherwise do nothing."""
        try:
            popup = WebDriverWait(self.driver, self._MULTI_LOGIN_POPUP_WAIT_S).until(
                EC.presence_of_element_located(self.MULTI_LOGIN_POPUP),
            )
        except TimeoutException:
            return
        proceed = popup.find_element(By.XPATH, self._PROCEED_IN_POPUP_XPATH)
        WebDriverWait(self.driver, self._MULTI_LOGIN_POPUP_WAIT_S).until(
            EC.element_to_be_clickable(proceed)
        )
        proceed.click()

    def is_logged_in(self) -> bool:
        """True after successful login: URL path is no longer `/login`, or a Sign out control appears."""

        def _past_login_screen(driver):
            path = urlparse(driver.current_url).path.rstrip("/").lower()
            if path and not path.endswith("/login"):
                return True
            sign_out = (
                "//*[self::a or self::button]"
                "[contains(translate(normalize-space(.), 'SIGNOUT', 'signout'), 'sign out')]"
            )
            return bool(driver.find_elements(By.XPATH, sign_out))

        try:
            WebDriverWait(self.driver, self._TIMEOUT_S).until(_past_login_screen)
            return True
        except TimeoutException:
            return False
