import pytest
from playwright.sync_api import Page, expect
from pages.login_page import LoginPage
from pages.inventory_page import InventoryPage
from pages.cart_page import CartPage
from pages.checkout_page import CheckoutPage

@pytest.mark.parametrize(
    "product_name",
    [
        "Sauce Labs Backpack",
        "Sauce Labs Bike Light",
        "Sauce Labs Bolt T-Shirt",
    ],
)
def test_buy_one_item(logged_in_page: Page, product_name):
    
    inventory_page = InventoryPage(logged_in_page)
    cart_page = CartPage(logged_in_page)
    checkout_page = CheckoutPage(logged_in_page)

    inventory_page.add_to_cart(product_name)
    expect(inventory_page.cart_badge).to_have_text("1")

    inventory_page.go_to_cart()
    expect(logged_in_page).to_have_url("https://www.saucedemo.com/cart.html")
    expect(cart_page.item_name).to_have_text(product_name)

    cart_page.go_to_checkout()
    checkout_page.fill_details("Test", "User", "3000")
    checkout_page.finish()

    expect(checkout_page.complete_header).to_have_text("Thank you for your order!")