"""Р-22: StudentRepository на справжньому PostgreSQL. Тести за пунктами специфікації."""

from datetime import date

import pytest

from student_portal.exceptions import DuplicateStudentError, StudentNotFoundError
from student_portal.grades import Grade
from student_portal.people import Funding, Student
from student_portal.status import Status

pytestmark = pytest.mark.integration


def known_defect(issue: str):
    return pytest.mark.xfail(strict=True, reason=f"відомий дефект {issue}")


def student(sid, last_name, first_name="Олена", **kwargs):
    return Student(sid, first_name, last_name, **kwargs)


def last_names(students):
    return [s.last_name for s in students]


# --- create_schema -----------------------------------------------------------


def test_create_schema_is_idempotent(repository):
    # create_schema уже викликано у фікстурі; другий виклик не має падати
    repository.create_schema()
    repository.add(student(1, "Коваль"))
    assert repository.get(1).last_name == "Коваль"


# --- add / get ----------------------------------------------------------------


def test_added_student_is_returned_equal(repository):
    # Arrange
    original = Student(
        7,
        "Оксана",
        "Дем’яненко",
        [Grade("Python", 55, date(2026, 9, 1)), Grade("БД", 90, date(2026, 10, 1))],
        "o.d@example.edu",
        Funding.CONTRACT,
        Status.ON_LEAVE,
    )
    # Act
    repository.add(original)
    loaded = repository.get(7)
    # Assert
    assert loaded == original


def test_student_without_email_and_grades(repository):
    repository.add(student(2, "Мельник"))
    loaded = repository.get(2)
    assert (loaded.email, loaded.grades) == (None, [])


def test_get_returns_grades_ordered_by_date(repository):
    # Arrange: оцінки додано не в порядку дат
    repository.add(
        student(
            1,
            "Коваль",
            grades=[
                Grade("C", 70, date(2026, 10, 20)),
                Grade("A", 80, date(2026, 9, 1)),
                Grade("B", 90, date(2026, 10, 1)),
            ],
        )
    )
    # Act
    loaded = repository.get(1)
    # Assert
    assert [g.course for g in loaded.grades] == ["A", "B", "C"]


def test_get_missing_student_raises(repository):
    with pytest.raises(StudentNotFoundError):
        repository.get(404)


@known_defect("#36")
def test_duplicate_id_raises_duplicate_student_error(repository):
    repository.add(student(1, "Коваль"))
    with pytest.raises(DuplicateStudentError):
        repository.add(student(1, "Мельник"))


@known_defect("#36")
def test_repository_is_usable_after_duplicate_id(repository):
    # Arrange
    repository.add(student(1, "Коваль"))
    # Act
    with pytest.raises(Exception):  # noqa: B017 - тип перевіряє попередній тест
        repository.add(student(1, "Мельник", grades=[Grade("Python", 90)]))
    # Assert: вміст не змінився, і репозиторієм можна користуватися далі
    assert repository.get(1).last_name == "Коваль"
    assert repository.get(1).grades == []


# --- add_grade ------------------------------------------------------------------


def test_add_grade_appends_grade(repository):
    repository.add(student(1, "Коваль", grades=[Grade("A", 80, date(2026, 9, 1))]))
    repository.add_grade(1, Grade("B", 61, date(2026, 10, 1)))
    assert [(g.course, g.score) for g in repository.get(1).grades] == [
        ("A", 80),
        ("B", 61),
    ]


def test_add_grade_to_missing_student_raises_and_keeps_repository_usable(repository):
    with pytest.raises(StudentNotFoundError):
        repository.add_grade(404, Grade("A", 80))
    repository.add(student(1, "Коваль"))
    assert repository.get(1).last_name == "Коваль"


# --- find ---------------------------------------------------------------------

GROUP = [
    student(1, "Коваль"),
    student(2, "Ковальчук"),
    student(3, "Мельник"),
    student(4, "Сто%ваг"),
    student(5, "Під_кова"),
]


@pytest.fixture
def filled(repository):
    for s in GROUP:
        repository.add(s)
    return repository


@pytest.mark.parametrize(
    ("query", "expected"),
    [
        pytest.param("Коваль", ["Коваль", "Ковальчук"], id="exact-case"),
        pytest.param("валь", ["Коваль", "Ковальчук"], id="middle"),
        pytest.param("  Мельник  ", ["Мельник"], id="spaces-trimmed"),
        pytest.param("", sorted(s.last_name for s in GROUP), id="empty-returns-all"),
        pytest.param("   ", sorted(s.last_name for s in GROUP), id="spaces-only-all"),
        pytest.param("Тарас", [], id="not-found"),
        pytest.param(
            "коваль",
            ["Коваль", "Ковальчук"],
            id="lowercase-cyrillic",
            marks=known_defect("#37"),
        ),
        pytest.param(
            "МЕЛЬНИК", ["Мельник"], id="uppercase-cyrillic", marks=known_defect("#37")
        ),
        pytest.param("%", ["Сто%ваг"], id="percent-literal", marks=known_defect("#38")),
        pytest.param(
            "_", ["Під_кова"], id="underscore-literal", marks=known_defect("#38")
        ),
    ],
)
def test_find_by_last_name(filled, query, expected):
    # Act
    found = filled.find(query)
    # Assert
    assert sorted(last_names(found)) == sorted(expected)


@known_defect("#39")
def test_find_orders_same_last_name_by_first_name(repository):
    for sid, first in enumerate(["Олена", "Андрій", "Ірина"], start=1):
        repository.add(student(sid, "Коваль", first_name=first))
    assert [s.first_name for s in repository.find("Коваль")] == [
        "Андрій",
        "Ірина",
        "Олена",
    ]


@known_defect("#39")
def test_find_orders_by_ukrainian_alphabet(repository):
    # Arrange: Ґ, Є, І, Ї у Unicode стоять не там, де в абетці
    names = [
        "Яковенко",
        "Їжак",
        "Іваненко",
        "Євтушенко",
        "Ґудзь",
        "Гнатюк",
        "Андрієнко",
    ]
    for sid, name in enumerate(names, start=1):
        repository.add(student(sid, name))
    # Act
    found = repository.find("")
    # Assert
    assert last_names(found) == [
        "Андрієнко",
        "Гнатюк",
        "Ґудзь",
        "Євтушенко",
        "Іваненко",
        "Їжак",
        "Яковенко",
    ]
