import os
import pytest
from pages.login_page import LoginPage

@pytest.fixture()
def logged_in_page(page):
    login_page = LoginPage(page)
    login_page.open()

    username = os.environ["SAUCE_USERNAME"]
    password = os.environ["SAUCE_PASSWORD"]
    login_page.login(username, password)
    
    yield page