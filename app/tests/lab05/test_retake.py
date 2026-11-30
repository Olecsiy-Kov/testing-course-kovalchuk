"""Р-21: дата перескладання. Тести написано до коду (TDD)."""

from datetime import date

from student_portal.retake import retake_date

SEMESTER_END = date(2026, 12, 31)


def test_exam_on_monday_gives_monday_a_week_later():
    # Arrange
    exam = date(2026, 11, 2)  # понеділок
    # Act
    result = retake_date(exam, SEMESTER_END)
    # Assert
    assert result == date(2026, 11, 9)


def test_exam_on_tuesday_gives_tuesday_a_week_later():
    # Arrange
    exam = date(2026, 11, 3)  # вівторок
    # Act
    result = retake_date(exam, SEMESTER_END)
    # Assert
    assert result == date(2026, 11, 10)


def test_saturday_moves_to_monday():
    # Arrange
    exam = date(2026, 11, 7)  # субота, +7 — теж субота 14.11
    # Act
    result = retake_date(exam, SEMESTER_END)
    # Assert
    assert result == date(2026, 11, 16)


def test_sunday_moves_to_monday():
    # Arrange
    exam = date(2026, 11, 8)  # неділя, +7 — неділя 15.11
    # Act
    result = retake_date(exam, SEMESTER_END)
    # Assert
    assert result == date(2026, 11, 16)


def test_holiday_moves_to_next_working_day():
    # Arrange
    exam = date(2026, 11, 2)
    holidays = [date(2026, 11, 9)]  # понеділок — свято
    # Act
    result = retake_date(exam, SEMESTER_END, holidays)
    # Assert
    assert result == date(2026, 11, 10)


def test_several_holidays_in_a_row():
    # Arrange
    exam = date(2026, 11, 2)
    holidays = [date(2026, 11, 9), date(2026, 11, 10)]
    # Act
    result = retake_date(exam, SEMESTER_END, holidays)
    # Assert
    assert result == date(2026, 11, 11)


def test_weekend_followed_by_holiday_on_monday():
    # Arrange
    exam = date(2026, 11, 7)  # +7 — субота 14.11
    holidays = [date(2026, 11, 16)]
    # Act
    result = retake_date(exam, SEMESTER_END, holidays)
    # Assert
    assert result == date(2026, 11, 17)


# Тимчасово закоментовано: перевірка контрольної точки покриття (ЛР 5, завдання 5.4)
# def test_no_date_after_semester_end_raises_with_end_date():
#     # Arrange
#     exam = date(2026, 12, 23)  # +7 — середа 30.12
#     semester_end = date(2026, 12, 29)
#     # Act / Assert
#     with pytest.raises(NoRetakeDateError, match="29.12.2026"):
#         retake_date(exam, semester_end)


def test_retake_on_last_day_of_semester_is_allowed():
    # Arrange
    exam = date(2026, 12, 23)  # +7 — середа 30.12
    semester_end = date(2026, 12, 30)
    # Act
    result = retake_date(exam, semester_end)
    # Assert
    assert result == semester_end


# def test_weekend_after_last_friday_of_semester_raises():
#     # Arrange
#     exam = date(2026, 12, 19)  # +7 — субота 26.12, найближчий робочий — пн 28.12
#     semester_end = date(2026, 12, 25)  # п'ятниця
#     # Act / Assert
#     with pytest.raises(NoRetakeDateError, match="25.12.2026"):
#         retake_date(exam, semester_end)
