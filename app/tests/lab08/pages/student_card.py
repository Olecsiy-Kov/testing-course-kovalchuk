"""Картка студента: ім'я, середній бал, оцінки, нова оцінка."""

from playwright.sync_api import Locator, Page


class StudentCard:
    def __init__(self, page: Page) -> None:
        self.page = page
        self.name = page.locator("#card-name")
        self.average = page.locator("#card-average")
        self.grades = page.locator("#grades tr")
        self.grade_form = page.get_by_role("heading", name="Нова оцінка")
        self.course = page.get_by_label("Дисципліна")
        self.score = page.get_by_label("Бали")
        self.submit = page.get_by_role("button", name="Виставити")
        self.back = page.get_by_role("button", name="До списку")
        self.message = page.get_by_role("status")
        self.error = page.get_by_role("alert")

    def grade_row(self, course: str) -> Locator:
        return self.grades.filter(has_text=course)

    def add_grade(self, course: str, score: str) -> None:
        self.course.fill(course)
        self.score.fill(score)
        self.submit.click()

    def back_to_list(self) -> None:
        self.back.click()
