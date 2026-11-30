"""Сторінка входу і заголовок з роллю."""

from playwright.sync_api import Page


class LoginPage:
    """Форма входу за токеном."""

    def __init__(self, page: Page, base_url: str) -> None:
        self.page = page
        self.base_url = base_url
        self.token = page.get_by_label("Токен")
        self.submit = page.get_by_role("button", name="Увійти")
        self.error = page.get_by_role("alert")
        self.role = page.locator("#role")
        self.logout_button = page.get_by_role("button", name="Вийти")

    def open(self) -> "LoginPage":
        self.page.goto(self.base_url + "/")
        return self

    def login(self, token: str) -> None:
        self.token.fill(token)
        self.submit.click()

    def logout(self) -> None:
        self.logout_button.click()
