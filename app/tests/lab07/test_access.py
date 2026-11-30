"""Р-23: контроль доступу — таблиця «роль × запит → очікуваний код».

Ролі: без токена, невідомий токен, адміністратор, викладач, студент 1 (до власних
даних і до даних студента 2). Порядок перевірок за Р-23: 401 → 403 → 404/409/422,
тому студент отримує 403 на чужі дані навіть для неіснуючого id.

Запити, що змінюють дані (POST, PUT, DELETE), у рядках з 403 спрямовано на
студента, створеного саме для цього тесту (шлях з {new}), щоб зламаний контроль
доступу не зіпсував даних, які читають інші тести.
"""

import itertools

import pytest
from conftest import client_for
from lab07_helpers import known_defect

_emails = itertools.count(1)

NONE, BAD = None, "unknown-token"
ADMIN, TEACHER, S1 = "admin-token", "teacher-token", "student-1-token"

STUDENT = {"first_name": "Тарас", "last_name": "Гнатюк"}
GRADE = {"course": "QA", "score": 75}


def row(token, method, path, expected, defect=None):
    who = token or "no-token"
    marks = [known_defect(defect)] if defect else []
    return pytest.param(
        token,
        method,
        path,
        expected,
        marks=marks,
        id=f"{who}-{method}-{path}-{expected}",
    )


MATRIX = [
    # GET /api/students
    row(NONE, "GET", "/api/students", 401),
    row(BAD, "GET", "/api/students", 401),
    row(ADMIN, "GET", "/api/students", 200),
    row(TEACHER, "GET", "/api/students", 200),
    row(S1, "GET", "/api/students", 403),
    # POST /api/students
    row(NONE, "POST", "/api/students", 401),
    row(BAD, "POST", "/api/students", 401),
    row(ADMIN, "POST", "/api/students", 201),
    row(TEACHER, "POST", "/api/students", 403),
    row(S1, "POST", "/api/students", 403),
    # GET /api/students/{id}
    row(NONE, "GET", "/api/students/1", 401),
    row(BAD, "GET", "/api/students/1", 401),
    row(ADMIN, "GET", "/api/students/1", 200),
    row(TEACHER, "GET", "/api/students/1", 200),
    row(S1, "GET", "/api/students/1", 200),
    row(S1, "GET", "/api/students/2", 403),
    row(S1, "GET", "/api/students/999999", 403),
    row(ADMIN, "GET", "/api/students/999999", 404),
    # PUT /api/students/{id}
    row(NONE, "PUT", "/api/students/{new}", 401),
    row(BAD, "PUT", "/api/students/{new}", 401),
    row(ADMIN, "PUT", "/api/students/{new}", 200),
    row(TEACHER, "PUT", "/api/students/{new}", 403, defect="#44"),
    row(S1, "PUT", "/api/students/1", 403),
    row(S1, "PUT", "/api/students/{new}", 403),
    # DELETE /api/students/{id}
    row(NONE, "DELETE", "/api/students/{new}", 401),
    row(BAD, "DELETE", "/api/students/{new}", 401),
    row(TEACHER, "DELETE", "/api/students/{new}", 403),
    row(S1, "DELETE", "/api/students/1", 403),
    row(S1, "DELETE", "/api/students/{new}", 403),
    row(ADMIN, "DELETE", "/api/students/{new}", 204),
    # POST /api/grades
    row(NONE, "POST", "/api/grades", 401),
    row(BAD, "POST", "/api/grades", 401),
    row(ADMIN, "POST", "/api/grades", 403),
    row(TEACHER, "POST", "/api/grades", 201),
    row(S1, "POST", "/api/grades", 403),
    # GET /api/students/{id}/grades
    row(NONE, "GET", "/api/students/1/grades", 401),
    row(BAD, "GET", "/api/students/1/grades", 401),
    row(ADMIN, "GET", "/api/students/1/grades", 200),
    row(TEACHER, "GET", "/api/students/1/grades", 200),
    row(S1, "GET", "/api/students/1/grades", 200),
    row(S1, "GET", "/api/students/2/grades", 403, defect="#45"),
    row(S1, "GET", "/api/students/999999/grades", 403, defect="#45"),
]


@pytest.fixture
def own_student(admin):
    """Студент, створений для одного рядка таблиці, щоб зміни не зачепили інших."""
    body = {**STUDENT, "email": f"access{next(_emails)}@students.example.edu"}
    response = admin.post("/api/students", json=body)
    assert response.status_code == 201
    return response.json()


@pytest.mark.parametrize(("token", "method", "path", "expected"), MATRIX)
def test_access_control(base_url, own_student, token, method, path, expected):
    # Arrange
    path = path.replace("{new}", str(own_student["id"]))
    email = f"access{next(_emails)}@students.example.edu"
    body = None
    if path == "/api/grades":
        body = {**GRADE, "student_id": own_student["id"]}
    elif method in ("POST", "PUT"):
        body = {**STUDENT, "email": email}
    # Act
    with client_for(base_url, token) as client:
        response = client.request(method, path, json=body)
    # Assert
    assert response.status_code == expected


@known_defect("#46")
def test_token_without_bearer_scheme_is_rejected(base_url):
    # Р-23: токен передають у заголовку «Authorization: Bearer <токен>»
    import httpx

    with httpx.Client(base_url=base_url, timeout=5) as client:
        response = client.get("/api/students", headers={"Authorization": "admin-token"})
    assert response.status_code == 401
