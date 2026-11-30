"""Р-25: сценарії вебінтерфейсу для трьох ролей (Playwright, Page Object)."""

import re

import pytest
from playwright.sync_api import expect

from .conftest import known_defect
from .pages.students_page import StudentsPage

pytestmark = pytest.mark.e2e

# --- Вхід --------------------------------------------------------------------


@pytest.mark.parametrize(
    ("token", "role"),
    [
        ("admin-token", "Адміністратор"),
        ("teacher-token", "Викладач"),
        ("student-1-token", "Студент"),
    ],
)
def test_login_shows_role_and_logout_returns_to_form(login, token, role):
    # Act
    login.login(token)
    # Assert
    expect(login.role).to_have_text(role)
    login.logout()
    expect(login.token).to_be_visible()
    expect(login.logout_button).to_be_hidden()


def test_unknown_token_shows_alert_and_keeps_form(login):
    login.login("wrong-token")
    expect(login.error).to_have_text("Невідомий токен")
    expect(login.token).to_be_visible()


# --- Що бачить кожна роль ----------------------------------------------------


def test_student_sees_only_own_card_without_back_button(login, card):
    login.login("student-1-token")
    expect(card.name).to_have_text("Коваль Олена")
    expect(card.back).to_be_hidden()
    expect(card.grade_form).to_be_hidden()
    expect(login.page.get_by_role("heading", name="Студенти групи")).to_be_hidden()


def test_admin_sees_add_form_and_delete_buttons(as_admin):
    expect(as_admin.add_form).to_be_visible()
    expect(as_admin.delete_button("Коваль Олена")).to_be_visible()


def test_teacher_sees_list_without_add_form_and_delete(as_teacher):
    expect(as_teacher.heading).to_be_visible()
    expect(as_teacher.add_form).to_be_hidden()
    expect(as_teacher.delete_button("Коваль Олена")).to_have_count(0)


# --- Таблиця --------------------------------------------------------------


def test_list_shows_columns_and_total(as_teacher):
    row = as_teacher.row_for("Коваль Олена")
    expect(row.locator("td").nth(1)).to_have_text("o.koval@students.example.edu")
    expect(as_teacher.total).to_have_text(re.compile(r"Усього: \d+"))


def test_student_without_grades_has_dash(as_teacher):
    expect(as_teacher.average_of("Ткачук Софія")).to_have_text("-")


@pytest.mark.parametrize(
    ("name", "average"),
    [
        pytest.param("Коваль Олена", "92,5", marks=known_defect("#50")),
        pytest.param("Шевчук Ірина", "82,0", marks=known_defect("#50")),
    ],
)
def test_average_has_one_decimal_with_comma(as_teacher, name, average):
    expect(as_teacher.average_of(name)).to_have_text(average)


# --- Пошук -------------------------------------------------------------------


def test_search_by_part_of_last_name(as_teacher):
    as_teacher.find("Ков")
    expect(as_teacher.rows).to_have_count(1)
    expect(as_teacher.row_for("Коваль Олена")).to_be_visible()


@known_defect("#51")
def test_search_ignores_case(as_teacher):
    as_teacher.find("коваль")
    expect(as_teacher.row_for("Коваль Олена")).to_be_visible()


def test_search_nothing_found(as_teacher):
    as_teacher.find("Неіснуюче")
    expect(as_teacher.nobody).to_be_visible()
    expect(as_teacher.rows).to_have_count(0)


# --- Додавання ---------------------------------------------------------------


def total_number(page: StudentsPage) -> int:
    page.wait_loaded()
    return int(page.total.inner_text().split(":")[1])


def test_add_student_success(as_admin, unique_email):
    # Arrange
    before = total_number(as_admin)
    # Act
    as_admin.add_student("Гнатюк", "Тарас", unique_email)
    # Assert
    expect(as_admin.message).to_have_text("Студента додано: Гнатюк Тарас")
    expect(as_admin.row_for(unique_email)).to_be_visible()
    expect(as_admin.total).to_have_text(f"Усього: {before + 1}")
    expect(as_admin.last_name).to_have_value("")
    expect(as_admin.email).to_have_value("")


def test_add_duplicate_email_shows_error_and_keeps_table(as_admin):
    # Arrange
    before = total_number(as_admin)
    # Act: email студентки 1 у верхньому регістрі
    as_admin.add_student("Двійник", "Олена", "O.KOVAL@students.example.edu")
    # Assert
    expect(as_admin.error).to_have_text("Помилка: email уже використовується")
    expect(as_admin.total).to_have_text(f"Усього: {before}")


@known_defect("#52")
def test_add_duplicate_email_keeps_entered_data(as_admin):
    as_admin.add_student("Двійник", "Олена", "O.KOVAL@students.example.edu")
    expect(as_admin.error).to_have_text("Помилка: email уже використовується")
    expect(as_admin.last_name).to_have_value("Двійник")
    expect(as_admin.email).to_have_value("O.KOVAL@students.example.edu")


@known_defect("#52")
def test_add_invalid_data_shows_error_and_keeps_entered_data(as_admin, unique_email):
    long_name = "Я" * 51  # Р-23: прізвище 1–50 символів
    as_admin.add_student(long_name, "Тарас", unique_email)
    expect(as_admin.error).to_have_text("Помилка: перевірте поля форми")
    expect(as_admin.last_name).to_have_value(long_name)


# --- Видалення ---------------------------------------------------------------


@pytest.fixture
def victim(as_admin, unique_email):
    """Студент, створений для тесту видалення (студентів з group.json не чіпаємо)."""
    as_admin.add_student("Видаленко", "Тест", unique_email)
    expect(as_admin.row_for(unique_email)).to_be_visible()
    return unique_email


def test_delete_ok_removes_row_and_shows_message(as_admin, victim):
    messages = as_admin.delete(victim, accept=True)
    expect(as_admin.row_for(victim)).to_have_count(0)
    expect(as_admin.message).to_have_text("Студента видалено")
    assert messages == ["Видалити студента Видаленко Тест?"]


@known_defect("#54")
def test_delete_ok_decrements_total(as_admin, victim):
    before = total_number(as_admin)
    as_admin.delete(victim, accept=True)
    expect(as_admin.message).to_have_text("Студента видалено")
    expect(as_admin.total).to_have_text(f"Усього: {before - 1}")


@known_defect("#53")
def test_delete_cancel_sends_no_request(as_admin, victim):
    # Arrange: позитивна ознака «нічого не сталося» — браузер не надіслав DELETE
    sent = []
    as_admin.page.on("request", lambda r: sent.append(r.method))
    before = total_number(as_admin)
    # Act
    as_admin.delete(victim, accept=False)
    # Контрольний запит після відповіді на діалог: події request надходять по
    # порядку, тож коли він завершився, DELETE (якби його надіслали) уже в sent
    as_admin.page.evaluate(
        "() => fetch('/api/me', {headers: {Authorization: 'Bearer admin-token'}})"
        ".then(r => r.status)"
    )
    # Assert
    assert "DELETE" not in sent
    expect(as_admin.row_for(victim)).to_be_visible()
    expect(as_admin.total).to_have_text(f"Усього: {before}")


# --- Картка і нова оцінка -----------------------------------------------------


def test_card_shows_name_average_and_grades(as_teacher, card):
    as_teacher.open_card("Коваль Олена")
    expect(card.name).to_have_text("Коваль Олена")
    expect(card.average).to_have_text("92,5")
    expect(card.grades).to_have_count(2)
    expect(card.grade_row("Python").locator("td")).to_have_text(
        ["Python", "95", "A", "2026-10-01"]
    )
    expect(card.back).to_be_visible()


def test_admin_does_not_see_grade_form(as_admin, card):
    as_admin.open_card("Коваль Олена")
    expect(card.name).to_have_text("Коваль Олена")
    expect(card.grade_form).to_be_hidden()


@pytest.fixture
def fresh_student(page, base_url, unique_email):
    """Студент без оцінок, створений через API для тестів оцінювання."""
    response = page.request.post(
        base_url + "/api/students",
        data={"first_name": "Оцінко", "last_name": "Новенький", "email": unique_email},
        headers={"Authorization": "Bearer admin-token"},
    )
    assert response.status == 201
    return response.json()


def test_teacher_adds_grade_and_average_updates(fresh_student, login, card):
    # Arrange
    login.login("teacher-token")
    students = StudentsPage(login.page).wait_loaded()
    students.open_card(fresh_student["email"])
    expect(card.average).to_have_text("-")
    # Act
    card.add_grade("Тестування ПЗ", "83")
    # Assert
    expect(card.message).to_have_text("Оцінку виставлено")
    expect(card.grade_row("Тестування ПЗ").locator("td").nth(2)).to_have_text("B")
    expect(card.average).to_have_text("83,0")


@pytest.mark.parametrize("score", ["101", "-1"])
def test_score_out_of_range_shows_error(fresh_student, login, card, score):
    login.login("teacher-token")
    StudentsPage(login.page).wait_loaded().open_card(fresh_student["email"])
    card.add_grade("Тестування ПЗ", score)
    expect(card.error).to_have_text("Помилка: бали від 0 до 100")
    expect(card.grades).to_have_count(0)


@known_defect("#55")
def test_list_is_current_after_returning_from_card(fresh_student, login, card):
    # Arrange
    login.login("teacher-token")
    students = StudentsPage(login.page).wait_loaded()
    students.open_card(fresh_student["email"])
    card.add_grade("Тестування ПЗ", "90")
    expect(card.message).to_have_text("Оцінку виставлено")
    # Act
    card.back_to_list()
    # Assert: середній бал у списку — актуальний (тут формат «90» прийнятний
    # для обох варіантів #50; перевіряємо саме оновлення значення)
    expect(students.average_of(fresh_student["email"])).not_to_have_text("-")
