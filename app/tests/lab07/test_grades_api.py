"""Р-23: POST /api/grades і GET /api/students/{id}/grades."""

from datetime import date

import pytest
from fastapi.testclient import TestClient
from jsonschema import Draft202012Validator, FormatChecker
from lab07_helpers import GRADE_SCHEMA, known_defect

from student_portal.api import create_app
from student_portal.group import Group
from student_portal.people import Student
from student_portal.status import Status

validator = Draft202012Validator(GRADE_SCHEMA, format_checker=FormatChecker())


@pytest.fixture
def student_id(created):
    return created[1]["id"]


@pytest.mark.parametrize(
    ("score", "ects"),
    [
        pytest.param(0, "Fx", id="0-Fx", marks=known_defect("#43")),
        pytest.param(1, "Fx", id="1"),
        pytest.param(59, "Fx", id="59"),
        pytest.param(60, "E", id="60"),
        pytest.param(66, "E", id="66"),
        pytest.param(67, "D", id="67"),
        pytest.param(74, "D", id="74"),
        pytest.param(75, "C", id="75"),
        pytest.param(81, "C", id="81"),
        pytest.param(82, "B", id="82"),
        pytest.param(89, "B", id="89"),
        pytest.param(90, "A", id="90"),
        pytest.param(100, "A", id="100"),
    ],
)
def test_valid_score_gives_201_and_ects(teacher, student_id, score, ects):
    # Act
    response = teacher.post(
        "/api/grades", json={"student_id": student_id, "course": "QA", "score": score}
    )
    # Assert
    assert response.status_code == 201
    body = response.json()
    assert list(validator.iter_errors(body)) == []
    assert (body["score"], body["ects"]) == (score, ects)
    assert body["graded_on"] == date.today().isoformat()


@pytest.mark.parametrize(
    "body",
    [
        pytest.param({"course": "QA", "score": -1}, id="score--1"),
        pytest.param({"course": "QA", "score": 101}, id="score-101"),
        pytest.param({"course": "QA", "score": 75.5}, id="score-fraction"),
        pytest.param({"course": "QA", "score": None}, id="score-null"),
        pytest.param({"course": "QA"}, id="score-missing"),
        pytest.param({"course": "", "score": 75}, id="course-empty"),
        pytest.param({"course": "К" * 101, "score": 75}, id="course-101"),
        pytest.param({"course": None, "score": 75}, id="course-null"),
    ],
)
def test_invalid_grade_body_gives_422(teacher, student_id, body):
    response = teacher.post("/api/grades", json={"student_id": student_id, **body})
    assert response.status_code == 422


def test_course_of_100_characters_is_accepted(teacher, student_id):
    body = {"student_id": student_id, "course": "К" * 100, "score": 75}
    assert teacher.post("/api/grades", json=body).status_code == 201


def test_grade_for_missing_student_gives_404(teacher):
    body = {"student_id": 999999, "course": "QA", "score": 75}
    assert teacher.post("/api/grades", json=body).status_code == 404


def test_grade_for_expelled_student_gives_409():
    # Arrange: API не має запиту зміни статусу, тому окремий застосунок з групою,
    # де студента вже відраховано
    group = Group("КН-11")
    group.add(Student(1, "Олена", "Коваль", status=Status.EXPELLED))
    with TestClient(create_app(group)) as client:
        # Act
        response = client.post(
            "/api/grades",
            json={"student_id": 1, "course": "QA", "score": 75},
            headers={"Authorization": "Bearer teacher-token"},
        )
    # Assert
    assert response.status_code == 409


def test_two_grades_update_average_and_are_listed_in_order(teacher, student_id):
    # Arrange / Act
    for course, score in [("Алгоритми", 70), ("Бази даних", 91)]:
        r = teacher.post(
            "/api/grades",
            json={"student_id": student_id, "course": course, "score": score},
        )
        assert r.status_code == 201
    student = teacher.get(f"/api/students/{student_id}").json()
    grades = teacher.get(f"/api/students/{student_id}/grades").json()
    # Assert
    assert student["average"] == pytest.approx(80.5)
    assert [(g["course"], g["ects"]) for g in grades] == [
        ("Алгоритми", "D"),
        ("Бази даних", "A"),
    ]
    for g in grades:
        assert list(validator.iter_errors(g)) == []


def test_grades_of_known_student_are_ordered_by_date(admin):
    grades = admin.get("/api/students/1/grades").json()
    assert [g["graded_on"] for g in grades] == ["2026-10-01", "2026-10-08"]
    assert [g["ects"] for g in grades] == ["A", "A"]
