import os
import pytest
import json
from playwright.sync_api import Page, expect
from pathlib import Path

DATA_FILE = Path(__file__).parent.parent / "test_data" / "login_cases.json"

with open(DATA_FILE) as file:
    invalid_login_cases = json.load(file)

@pytest.mark.smoke
@pytest.mark.regression
def test_login_with_valid_user(page: Page):
    # 1. Open the site
    page.goto("https://www.saucedemo.com/")

    # 2. Type username and password, then click Login
    page.locator("#user-name").fill(os.environ["SAUCE_USERNAME"])
    page.locator("#password").fill(os.environ["SAUCE_PASSWORD"])
    page.locator("#login-button").click()

    # 3. Expected result: we land on the Products page
    expect(page).to_have_url("https://www.saucedemo.com/inventory.html")
    expect(page.locator(".title")).to_have_text("Products")

@pytest.mark.regression
def test_login_with_wrong_password(page: Page):
    page.goto("https://www.saucedemo.com/")

    page.locator("#user-name").fill("standard_user")
    page.locator("#password").fill("wrong_password")
    page.locator("#login-button").click()

    # Expected: stay on the login page and see an error
    error = page.locator('[data-test="error"]')
    expect(error).to_be_visible()
    expect(error).to_contain_text("Username and password do not match")
    expect(page).to_have_url("https://www.saucedemo.com/")

@pytest.mark.regression
@pytest.mark.parametrize(
    "username, password, expected_error",
        invalid_login_cases
)
def test_login_with_invalid_details(page: Page, username, password, expected_error):
    page.goto("https://www.saucedemo.com/")
    page.locator("#user-name").fill(username)
    page.locator("#password").fill(password)
    page.locator("#login-button").click()

    error = page.locator('[data-test="error"]')
    expect(error).to_contain_text(expected_error)    