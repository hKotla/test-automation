from playwright.sync_api import Page

class CartPage: 
    def __init__(self, page: Page):
        self.page = page
        
        # Locators for this page        
        self.item_name = page.locator(".cart_item .inventory_item_name")
        self.checkout_button = page.locator("#checkout")

    def go_to_checkout(self):
        self.checkout_button.click()
