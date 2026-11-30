"""Дата перескладання (вимога Р-21)."""

from datetime import date, timedelta

MIN_DAYS_AFTER_EXAM = 7
SATURDAY = 5


def _is_working_day(day: date, holidays) -> bool:
    return day.weekday() < SATURDAY and day not in holidays


def retake_date(exam_date: date, semester_end: date, holidays=()) -> date:
    result = exam_date + timedelta(days=MIN_DAYS_AFTER_EXAM)
    while not _is_working_day(result, holidays):
        result += timedelta(days=1)
    return result
