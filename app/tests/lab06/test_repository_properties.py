"""Р-22: властивості StudentRepository на справжньому PostgreSQL."""

from datetime import date

import pytest
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

from student_portal.grades import Grade
from student_portal.people import Funding, Student
from student_portal.status import Status

pytestmark = pytest.mark.integration

# Кожен приклад відкочує власну точку збереження, тому спільна фікстура безпечна
per_example = settings(
    suppress_health_check=[HealthCheck.function_scoped_fixture],
    deadline=None,
    max_examples=60,
)

# PostgreSQL не зберігає символ NUL (U+0000) у TEXT; специфікація Р-22 про це
# мовчить — див. docs/lab06/03-integration.md, «прогалина у вимогах».
text = st.text(st.characters(blacklist_characters="\x00"), min_size=1, max_size=30)

grades = st.lists(
    st.builds(
        Grade,
        course=text,
        score=st.integers(0, 100),
        graded_on=st.dates(date(2000, 1, 1), date(2030, 12, 31)),
    ),
    max_size=6,
).map(lambda gs: sorted(gs, key=lambda g: g.graded_on))

students = st.builds(
    Student,
    id=st.integers(min_value=1, max_value=2**31 - 1),
    first_name=text,
    last_name=text,
    grades=grades,
    email=st.none() | st.emails(),
    funding=st.sampled_from(Funding),
    status=st.sampled_from(Status),
)


@per_example
@given(student=students)
def test_student_survives_round_trip(repository, student):
    with repository.connection.transaction(force_rollback=True):
        repository.add(student)
        assert repository.get(student.id) == student


last_names = st.lists(
    st.text(st.characters(categories=["L"]), min_size=1, max_size=8),
    min_size=1,
    max_size=8,
)


@per_example
@given(names=last_names, query=st.text(st.characters(categories=["L"]), max_size=3))
def test_find_matches_python_filter(repository, names, query):
    # Еталон: простий фільтр на Python з урахуванням регістру — так, як шукає
    # репозиторій зараз. Регістр і порядок перевіряють приклади (#37, #39).
    with repository.connection.transaction(force_rollback=True):
        for sid, name in enumerate(names, start=1):
            repository.add(Student(sid, "Ім'я", name))
        found = {s.id for s in repository.find(query)}
        expected = {sid for sid, name in enumerate(names, start=1) if query in name}
        assert found == expected
