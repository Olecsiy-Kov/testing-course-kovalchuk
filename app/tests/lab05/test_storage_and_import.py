"""Збереження групи, шляхи помилок імпорту (Р-19) і агрегати групи.

Тести додано за аналізом покриття (docs/lab05/04-coverage.md): це код, що
працює з даними користувача, і помилка в ньому губить або псує дані.
"""

import json
from datetime import date

import pytest

from student_portal.exceptions import ImportFormatError, StorageError
from student_portal.grades import Grade
from student_portal.group import Group
from student_portal.importer import import_students
from student_portal.people import Funding, Student
from student_portal.status import Status
from student_portal.storage import load_group, save_group

HEADER = "last_name;first_name;email;funding\n"


def known_defect(issue: str):
    return pytest.mark.xfail(strict=True, reason=f"відомий дефект {issue}")


@pytest.fixture
def group():
    g = Group("КН-11")
    g.add(Student(1, "Олена", "Коваль", email="o.koval@example.edu"))
    return g


def write_csv(tmp_path, text, encoding="utf-8"):
    path = tmp_path / "students.csv"
    path.write_text(text, encoding=encoding)
    return path


# --- storage.py ---------------------------------------------------------------


def test_save_and_load_keep_all_student_data(tmp_path):
    # Arrange
    group = Group("КН-11")
    group.add(
        Student(
            7,
            "Оксана",
            "Дем’яненко",
            [Grade("Python", 55, date(2026, 10, 1))],
            "o.d@example.edu",
            Funding.CONTRACT,
            Status.ON_LEAVE,
        )
    )
    path = tmp_path / "data" / "group.json"
    # Act
    save_group(group, path)
    loaded = load_group(path)
    # Assert
    s = loaded.get(7)
    assert (s.last_name, s.email, s.funding, s.status) == (
        "Дем’яненко",
        "o.d@example.edu",
        Funding.CONTRACT,
        Status.ON_LEAVE,
    )
    assert [(g.course, g.score, g.graded_on) for g in s.grades] == [
        ("Python", 55, date(2026, 10, 1))
    ]


def test_saved_file_keeps_cyrillic_readable(tmp_path):
    path = tmp_path / "group.json"
    save_group(Group("КН-11"), path)
    assert '"name": "КН-11"' in path.read_text(encoding="utf-8")


def test_load_missing_file_raises_storage_error(tmp_path):
    with pytest.raises(StorageError, match="не знайдено"):
        load_group(tmp_path / "nope.json")


@pytest.mark.parametrize(
    "content",
    [
        pytest.param("{not json", id="invalid-json"),
        pytest.param(json.dumps({"students": []}), id="no-name"),
        pytest.param(
            json.dumps({"name": "КН-11", "students": [{"id": 1}]}), id="no-names"
        ),
        pytest.param(
            json.dumps(
                {
                    "name": "КН-11",
                    "students": [
                        {"id": 1, "first_name": "А", "last_name": "Б", "status": "x"}
                    ],
                }
            ),
            id="unknown-status",
        ),
    ],
)
def test_load_corrupted_file_raises_storage_error(tmp_path, content):
    path = tmp_path / "group.json"
    path.write_text(content, encoding="utf-8")
    with pytest.raises(StorageError, match="неправильний формат"):
        load_group(path)


# --- importer.py: шляхи помилок Р-19 -----------------------------------------


def test_import_missing_file_raises_storage_error(group, tmp_path):
    with pytest.raises(StorageError, match="не знайдено"):
        import_students(group, tmp_path / "nope.csv")


@pytest.mark.parametrize(
    ("row", "message"),
    [
        pytest.param("Бондар;;i.b@example.edu;", "обов’язкові", id="no-first-name"),
        pytest.param(";Ігор;i.b@example.edu;", "обов’язкові", id="no-last-name"),
        pytest.param("Бондар;Ігор;;", "обов’язкові", id="no-email"),
        pytest.param("Бондар;Ігор;i.b@example.edu;грант", "фінансування", id="funding"),
        pytest.param("Бондар;Ігор;o.koval@example.edu;", "уже є", id="dup-exact"),
    ],
)
def test_invalid_row_is_rejected_with_row_number(group, tmp_path, row, message):
    # Arrange
    path = write_csv(tmp_path, HEADER + row + "\n")
    # Act / Assert
    with pytest.raises(ImportFormatError, match=f"рядок 2: .*{message}"):
        import_students(group, path)
    assert len(group) == 1


@known_defect("#14")
def test_duplicate_email_differing_in_case_is_rejected(group, tmp_path):
    path = write_csv(tmp_path, HEADER + "Бондар;Ігор;O.KOVAL@example.edu;\n")
    with pytest.raises(ImportFormatError):
        import_students(group, path)


@known_defect("#15")
def test_error_in_last_row_adds_nobody(group, tmp_path):
    # Arrange
    path = write_csv(
        tmp_path, HEADER + "Бондар;Ігор;i.b@example.edu;\nКрук;;o.k@example.edu;\n"
    )
    # Act
    with pytest.raises(ImportFormatError):
        import_students(group, path)
    # Assert
    assert len(group) == 1


@known_defect("#12")
def test_utf8_file_with_bom_is_imported(group, tmp_path):
    path = write_csv(
        tmp_path, HEADER + "Бондар;Ігор;i.b@example.edu;\n", encoding="utf-8-sig"
    )
    assert import_students(group, path) == 1


# --- group.py: агрегати --------------------------------------------------------


def test_group_aggregates():
    # Arrange
    group = Group("КН-11")
    group.add(Student(1, "Олена", "Коваль", [Grade("Python", 95), Grade("БД", 45)]))
    group.add(Student(2, "Андрій", "Мельник", [Grade("Python", 61)]))
    group.add(Student(3, "Ірина", "Шевчук"))
    # Act
    removed = group.remove(3)
    # Assert
    assert removed.last_name == "Шевчук"
    assert group.courses() == {"Python", "БД"}
    assert group.ects_distribution() == {"A": 1, "E": 1, "Fx": 1}
    assert group.average() == pytest.approx((70 + 61) / 2)
    assert Group("порожня").average() is None
