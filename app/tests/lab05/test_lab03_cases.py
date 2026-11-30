"""Тестові випадки ЛР 3 (Р-08, Р-17, Р-18), автоматизовані параметризованими тестами.

Ідентифікатори наборів даних збігаються з ідентифікаторами тестових випадків ЛР 3
(docs/lab03). Набори, що виявляють відомі дефекти, позначено xfail(strict=True)
з номером issue: коли дефект виправлять, тест стане XPASS і впаде, нагадавши
прибрати мітку й закрити issue.
"""

from datetime import date, timedelta

import pytest

from student_portal.corrections import correct_grade
from student_portal.exceptions import (
    CorrectionPeriodError,
    InvalidGradeError,
    InvalidTransitionError,
)
from student_portal.grades import Grade
from student_portal.people import Funding, Student
from student_portal.scholarship import Scholarship, scholarship
from student_portal.status import Event, Status

GRADED_ON = date(2026, 10, 1)


def known_defect(issue: str):
    return pytest.mark.xfail(strict=True, reason=f"відомий дефект {issue}")


def grades(*scores: int) -> list[Grade]:
    return [Grade(f"Дисципліна {i}", s) for i, s in enumerate(scores)]


# --- Р-08: класи еквівалентності та граничні значення -------------------------


@pytest.mark.parametrize(
    ("days", "new_score"),
    [
        pytest.param(4, 75, id="ТВ-EP-01"),
        pytest.param(4, 0, id="ТВ-BVA-02"),
        pytest.param(4, 100, id="ТВ-BVA-03"),
        pytest.param(0, 75, id="ТВ-BVA-06"),
        pytest.param(13, 75, id="ТВ-BVA-07"),
        pytest.param(14, 75, id="ТВ-BVA-08", marks=known_defect("#6")),
    ],
)
def test_correction_within_period_changes_only_score(days, new_score):
    # Arrange
    grade = Grade("Python", 70, GRADED_ON)
    today = GRADED_ON + timedelta(days=days)
    # Act
    corrected = correct_grade(grade, new_score, today=today)
    # Assert
    assert (corrected.course, corrected.score, corrected.graded_on) == (
        "Python",
        new_score,
        GRADED_ON,
    )


@pytest.mark.parametrize(
    ("days", "new_score", "error"),
    [
        pytest.param(
            -3, 75, CorrectionPeriodError, id="ТВ-EP-02", marks=known_defect("#5")
        ),
        pytest.param(30, 75, CorrectionPeriodError, id="ТВ-EP-03"),
        pytest.param(4, -20, InvalidGradeError, id="ТВ-EP-04"),
        pytest.param(4, 150, InvalidGradeError, id="ТВ-EP-05"),
        pytest.param(
            4, 75.5, InvalidGradeError, id="ТВ-EP-06", marks=known_defect("#7")
        ),
        pytest.param(
            4, "75", InvalidGradeError, id="ТВ-EP-07", marks=known_defect("#8")
        ),
        pytest.param(30, 150, CorrectionPeriodError, id="ТВ-EP-08"),
        pytest.param(4, -1, InvalidGradeError, id="ТВ-BVA-01"),
        pytest.param(4, 101, InvalidGradeError, id="ТВ-BVA-04"),
        pytest.param(
            -1, 75, CorrectionPeriodError, id="ТВ-BVA-05", marks=known_defect("#5")
        ),
        pytest.param(15, 75, CorrectionPeriodError, id="ТВ-BVA-09"),
    ],
)
def test_invalid_correction_is_rejected(days, new_score, error):
    # Arrange
    grade = Grade("Python", 70, GRADED_ON)
    today = GRADED_ON + timedelta(days=days)
    # Act / Assert
    with pytest.raises(error):
        correct_grade(grade, new_score, today=today)
    assert grade.score == 70


# --- Р-17: таблиця рішень (усі можливі правила повної таблиці + межі) --------


@pytest.mark.parametrize(
    ("funding", "scores", "expected"),
    [
        pytest.param(Funding.BUDGET, (), Scholarship.NONE, id="ТВ-DT-01-П1"),
        pytest.param(Funding.BUDGET, (70,), Scholarship.NONE, id="ТВ-DT-02-П2"),
        pytest.param(Funding.BUDGET, (80,), Scholarship.REGULAR, id="ТВ-DT-03-П3"),
        pytest.param(Funding.BUDGET, (95,), Scholarship.INCREASED, id="ТВ-DT-04-П4"),
        pytest.param(Funding.BUDGET, (59, 70), Scholarship.NONE, id="ТВ-DT-05-П6"),
        pytest.param(Funding.BUDGET, (100, 59), Scholarship.NONE, id="ТВ-DT-06-П7"),
        pytest.param(
            Funding.BUDGET,
            (100, 100, 100, 100, 59),
            Scholarship.NONE,
            id="ТВ-DT-07-П8",
            marks=known_defect("#9"),
        ),
        pytest.param(Funding.CONTRACT, (), Scholarship.NONE, id="ТВ-DT-08-П9"),
        pytest.param(Funding.CONTRACT, (70,), Scholarship.NONE, id="ТВ-DT-09-П10"),
        pytest.param(Funding.CONTRACT, (80,), Scholarship.NONE, id="ТВ-DT-10-П11"),
        pytest.param(Funding.CONTRACT, (95,), Scholarship.NONE, id="ТВ-DT-11-П12"),
        pytest.param(Funding.CONTRACT, (59, 70), Scholarship.NONE, id="ТВ-DT-12-П14"),
        pytest.param(Funding.CONTRACT, (100, 59), Scholarship.NONE, id="ТВ-DT-13-П15"),
        pytest.param(
            Funding.CONTRACT,
            (100, 100, 100, 100, 59),
            Scholarship.NONE,
            id="ТВ-DT-14-П16",
        ),
        pytest.param(
            Funding.BUDGET, (74, 75), Scholarship.NONE, id="ТВ-DT-15-avg-74.5"
        ),
        pytest.param(
            Funding.BUDGET, (75, 75), Scholarship.REGULAR, id="ТВ-DT-16-avg-75"
        ),
        pytest.param(
            Funding.BUDGET, (89, 90), Scholarship.REGULAR, id="ТВ-DT-17-avg-89.5"
        ),
        pytest.param(
            Funding.BUDGET, (90, 90), Scholarship.INCREASED, id="ТВ-DT-18-avg-90"
        ),
        pytest.param(
            Funding.BUDGET, (60, 100), Scholarship.REGULAR, id="ТВ-DT-19-E-not-Fx"
        ),
    ],
)
def test_scholarship_decision_table(funding, scores, expected):
    # Arrange
    student = Student(1, "Олена", "Коваль", grades(*scores), funding=funding)
    # Act
    result = scholarship(student)
    # Assert
    assert result is expected


@known_defect("#21 (питання до замовника)")
def test_scholarship_for_expelled_student_is_none():
    # Arrange: ТВ-DT-20
    student = Student(1, "Олена", "Коваль", grades(95), status=Status.EXPELLED)
    # Act
    result = scholarship(student)
    # Assert
    assert result is Scholarship.NONE


# --- Р-18: переходи станів ---------------------------------------------------


def test_all_valid_transitions_in_one_sequence():
    # Arrange: ТВ-ST-01, новий студент
    student = Student(1, "Олена", "Коваль")
    steps = [
        (Event.TAKE_LEAVE, Status.ON_LEAVE),
        (Event.RETURN, Status.ACTIVE),
        (Event.EXPEL, Status.EXPELLED),
        (Event.REINSTATE, Status.ACTIVE),
        (Event.TAKE_LEAVE, Status.ON_LEAVE),
        (Event.EXPEL, Status.EXPELLED),
        (Event.REINSTATE, Status.ACTIVE),
        (Event.GRADUATE, Status.GRADUATED),
    ]
    # Act
    student.add_grade(Grade("Python", 80))
    statuses = [student.change_status(event) for event, _ in steps]
    # Assert
    assert [g.score for g in student.grades] == [80]
    assert statuses == [status for _, status in steps]


def test_graduate_with_fx_is_rejected():
    # Arrange: ТВ-ST-02, умова «немає Fx» хибна
    student = Student(1, "Олена", "Коваль")
    student.add_grade(Grade("Python", 50))
    # Act / Assert
    with pytest.raises(InvalidTransitionError):
        student.change_status(Event.GRADUATE)
    assert student.status is Status.ACTIVE
    assert [g.score for g in student.grades] == [50]


ADD_GRADE = "виставити оцінку"


@pytest.mark.parametrize(
    ("status", "event"),
    [
        pytest.param(Status.ACTIVE, Event.RETURN, id="ТВ-ST-03"),
        pytest.param(Status.ACTIVE, Event.REINSTATE, id="ТВ-ST-04"),
        pytest.param(Status.ON_LEAVE, Event.TAKE_LEAVE, id="ТВ-ST-05"),
        pytest.param(Status.ON_LEAVE, Event.REINSTATE, id="ТВ-ST-06"),
        pytest.param(Status.ON_LEAVE, Event.GRADUATE, id="ТВ-ST-07"),
        pytest.param(
            Status.ON_LEAVE, ADD_GRADE, id="ТВ-ST-08", marks=known_defect("#10")
        ),
        pytest.param(Status.EXPELLED, Event.TAKE_LEAVE, id="ТВ-ST-09"),
        pytest.param(Status.EXPELLED, Event.RETURN, id="ТВ-ST-10"),
        pytest.param(Status.EXPELLED, Event.EXPEL, id="ТВ-ST-11"),
        pytest.param(Status.EXPELLED, Event.GRADUATE, id="ТВ-ST-12"),
        pytest.param(Status.EXPELLED, ADD_GRADE, id="ТВ-ST-13"),
        pytest.param(Status.GRADUATED, Event.TAKE_LEAVE, id="ТВ-ST-14"),
        pytest.param(Status.GRADUATED, Event.RETURN, id="ТВ-ST-15"),
        pytest.param(
            Status.GRADUATED, Event.EXPEL, id="ТВ-ST-16", marks=known_defect("#11")
        ),
        pytest.param(Status.GRADUATED, Event.REINSTATE, id="ТВ-ST-17"),
        pytest.param(Status.GRADUATED, Event.GRADUATE, id="ТВ-ST-18"),
        pytest.param(
            Status.GRADUATED, ADD_GRADE, id="ТВ-ST-19", marks=known_defect("#10")
        ),
    ],
)
def test_invalid_transition_changes_nothing(status, event):
    # Arrange
    student = Student(1, "Олена", "Коваль", [Grade("Python", 80)], status=status)
    # Act / Assert
    with pytest.raises(InvalidTransitionError):
        if event == ADD_GRADE:
            student.add_grade(Grade("Бази даних", 90))
        else:
            student.change_status(event)
    assert student.status is status
    assert [g.score for g in student.grades] == [80]
