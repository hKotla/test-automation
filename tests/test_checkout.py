from playwright.sync_api import Page, expect


def test_buy_one_item(page: Page):
    # Log in
    page.goto("https://www.saucedemo.com/")
    page.locator("#user-name").fill("standard_user")
    page.locator("#password").fill("secret_sauce")
    page.locator("#login-button").click()

    # Add the backpack to the cart
    page.locator('[data-test="add-to-cart-sauce-labs-backpack"]').click()
    expect(page.locator(".shopping_cart_badge")).to_have_text("1")

    # Go to the cart and check the item is there
    page.locator(".shopping_cart_link").click()
    expect(page.locator(".inventory_item_name")).to_have_text("Sauce Labs Backpack")

    # Checkout: fill in details
    page.locator("#checkout").click()
    page.locator("#first-name").fill("Test")
    page.locator("#last-name").fill("User")
    page.locator("#postal-code").fill("3000")
    page.locator("#continue").click()

    # Finish and confirm the order
    page.locator("#finish").click()
    expect(page.locator(".complete-header")).to_have_text("Thank you for your order!")