"""Р-23: ресурс /api/students. Тести за техніками ЛР 3."""

import pytest
from jsonschema import Draft202012Validator, FormatChecker
from lab07_helpers import STUDENT_SCHEMA, known_defect

validator = Draft202012Validator(STUDENT_SCHEMA, format_checker=FormatChecker())


def assert_student(body):
    errors = list(validator.iter_errors(body))
    assert errors == [], [e.message for e in errors]


# --- GET /api/students ------------------------------------------------------


def test_list_matches_schema_and_contains_known_average(admin):
    # Act
    response = admin.get("/api/students")
    # Assert
    assert response.status_code == 200
    students = response.json()
    for s in students:
        assert_student(s)
    koval = next(s for s in students if s["id"] == 1)
    assert (koval["last_name"], koval["average"], koval["group"]) == (
        "Коваль",
        92.5,
        "КН-11",
    )


def test_group_filter_returns_only_that_group(teacher):
    response = teacher.get("/api/students", params={"group": "КН-11"})
    assert response.status_code == 200
    assert response.json()
    assert {s["group"] for s in response.json()} == {"КН-11"}


def test_unknown_group_gives_empty_list(teacher):
    response = teacher.get("/api/students", params={"group": "ХХ-99"})
    assert (response.status_code, response.json()) == (200, [])


# --- POST /api/students ---------------------------------------------------------


def test_create_returns_201_location_and_reads_back(admin, new_student):
    # Act
    response = admin.post("/api/students", json=new_student)
    # Assert
    assert response.status_code == 201
    body = response.json()
    assert_student(body)
    assert response.headers["Location"] == f"/api/students/{body['id']}"
    assert body["average"] is None
    again = admin.get(response.headers["Location"])
    assert (again.status_code, again.json()) == (200, body)


def test_unknown_body_fields_are_ignored(admin, new_student):
    response = admin.post("/api/students", json={**new_student, "role": "admin"})
    assert response.status_code == 201
    assert "role" not in response.json()


@pytest.mark.parametrize("length", [1, 50], ids=["len-1", "len-50"])
@pytest.mark.parametrize("field", ["first_name", "last_name"])
def test_name_length_boundaries_are_accepted(admin, new_student, field, length):
    response = admin.post("/api/students", json={**new_student, field: "Я" * length})
    assert response.status_code == 201
    assert response.json()[field] == "Я" * length


@pytest.mark.parametrize(
    "value",
    [
        pytest.param("", id="len-0"),
        pytest.param("Я" * 51, id="len-51"),
        pytest.param(None, id="null"),
        pytest.param(42, id="not-string"),
    ],
)
@pytest.mark.parametrize("field", ["first_name", "last_name"])
def test_invalid_name_is_rejected(admin, new_student, field, value):
    response = admin.post("/api/students", json={**new_student, field: value})
    assert response.status_code == 422


@pytest.mark.parametrize(
    "email",
    [
        pytest.param("not-an-email", id="no-at"),
        pytest.param("a@", id="no-domain"),
        pytest.param("", id="empty"),
        pytest.param(None, id="null"),
    ],
)
def test_invalid_email_is_rejected(admin, new_student, email):
    response = admin.post("/api/students", json={**new_student, "email": email})
    assert response.status_code == 422


@pytest.mark.parametrize("field", ["first_name", "last_name", "email"])
def test_missing_field_is_rejected(admin, new_student, field):
    body = {k: v for k, v in new_student.items() if k != field}
    assert admin.post("/api/students", json=body).status_code == 422


def test_duplicate_email_in_other_case_is_rejected_on_create(admin, new_student):
    admin.post("/api/students", json=new_student)
    duplicate = {**new_student, "email": new_student["email"].upper()}
    assert admin.post("/api/students", json=duplicate).status_code == 409


# --- PUT /api/students/{id} ------------------------------------------------------


def test_update_changes_data_visible_on_next_get(admin, created, new_student):
    # Arrange
    location, body = created
    changed = {**new_student, "last_name": "Гнатюк-Шевченко"}
    # Act
    response = admin.put(location, json=changed)
    # Assert
    assert response.status_code == 200
    assert_student(response.json())
    assert admin.get(location).json()["last_name"] == "Гнатюк-Шевченко"
    assert admin.get(location).json()["id"] == body["id"]


def test_update_with_own_email_is_allowed(admin, created, new_student):
    location, _ = created
    response = admin.put(location, json={**new_student, "first_name": "Остап"})
    assert response.status_code == 200


@known_defect("#41")
def test_update_to_email_of_other_student_in_other_case_is_rejected(admin, created):
    location, _ = created
    other = {
        "first_name": "Олена",
        "last_name": "Коваль",
        "email": "O.KOVAL@students.example.edu",  # email студента з id 1
    }
    assert admin.put(location, json=other).status_code == 409


def test_update_invalid_body_is_rejected(admin, created, new_student):
    location, _ = created
    assert admin.put(location, json={**new_student, "email": "x"}).status_code == 422


def test_update_missing_student_gives_404(admin, new_student):
    assert admin.put("/api/students/999999", json=new_student).status_code == 404


# --- DELETE /api/students/{id} ----------------------------------------------------


def test_delete_gives_204_without_body_then_404(admin, created):
    # Arrange
    location, _ = created
    # Act
    response = admin.delete(location)
    # Assert
    assert (response.status_code, response.content) == (204, b"")
    assert admin.get(location).status_code == 404


@known_defect("#42")
def test_delete_missing_student_gives_404(admin):
    assert admin.delete("/api/students/999999").status_code == 404


def test_get_missing_student_gives_404(admin):
    assert admin.get("/api/students/999999").status_code == 404
