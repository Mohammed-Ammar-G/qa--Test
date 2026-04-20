from pages.login_page import LoginPage


def test_login_success(driver):
    login = LoginPage(driver)

    login.open()
    login.enter_username("ammar@recruiterflow.com")
    login.enter_password("Ammar103#")
    login.click_login()

    assert login.is_logged_in()
