from playwright.sync_api import Page, expect


def test_login_with_valid_user(page: Page):
    # 1. Open the site
    page.goto("https://www.saucedemo.com/")

    # 2. Type username and password, then click Login
    page.locator("#user-name").fill("standard_user")
    page.locator("#password").fill("secret_sauce")
    page.locator("#login-button").click()

    # 3. Expected result: we land on the Products page
    expect(page).to_have_url("https://www.saucedemo.com/inventory.html")
    expect(page.locator(".title")).to_have_text("Products")