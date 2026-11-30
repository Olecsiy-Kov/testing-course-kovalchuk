"""Тести, що вбивають мутантів, які пережили тести ЛР 5 (docs/lab06/01-mutation.md)."""

from datetime import date

import pytest

from student_portal.corrections import correct_grade
from student_portal.exceptions import CorrectionPeriodError
from student_portal.grades import Grade


@pytest.mark.parametrize(
    ("graded_on", "today", "deadline"),
    [
        pytest.param(date(2026, 10, 1), date(2026, 10, 31), "15.10.2026", id="d=30"),
        pytest.param(
            date(2026, 12, 25), date(2027, 1, 20), "08.01.2027", id="new-year"
        ),
    ],
)
def test_expired_correction_message_names_last_allowed_day(graded_on, today, deadline):
    # Arrange: специфікація Р-08 (ЛР 3, п. 1.3) наводить повідомлення
    # «виправити оцінку можна до 15.10.2026 включно» для оцінки від 01.10.2026
    grade = Grade("Python", 70, graded_on)
    # Act / Assert
    with pytest.raises(CorrectionPeriodError, match=f"до {deadline} включно"):
        correct_grade(grade, 75, today=today)
