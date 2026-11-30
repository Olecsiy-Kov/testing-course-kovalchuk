"""Нестабільність: перевірка одразу після кліку проти перевірки з повтором.

FLAKY_DEMO=1 вмикає наївний тест; PORTAL_MAX_DELAY додає випадкову затримку API.
"""

import os

import pytest
from playwright.sync_api import expect

from .pages.login_page import LoginPage
from .pages.students_page import StudentsPage

pytestmark = pytest.mark.e2e

EXPECTED = "Студента додано: Нестабільний Тест"


def add(page, base_url, email):
    LoginPage(page, base_url).open().login("admin-token")
    students = StudentsPage(page).wait_loaded()
    students.add_student("Нестабільний", "Тест", email)
    return students


@pytest.mark.skipif(
    not os.environ.get("FLAKY_DEMO"), reason="демонстрація нестабільності: FLAKY_DEMO=1"
)
@pytest.mark.parametrize("attempt", range(20))
def test_naive_text_right_after_click(page, base_url, unique_email, attempt):
    students = add(page, base_url, unique_email)
    assert students.message.text_content() == EXPECTED


@pytest.mark.parametrize("attempt", range(20))
def test_web_first_assertion(page, base_url, unique_email, attempt):
    students = add(page, base_url, unique_email)
    expect(students.message).to_have_text(EXPECTED)
