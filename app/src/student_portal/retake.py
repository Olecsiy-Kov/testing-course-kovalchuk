"""Дата перескладання (вимога Р-21)."""

from datetime import date, timedelta


def retake_date(exam_date: date, semester_end: date, holidays=()) -> date:
    result = exam_date + timedelta(days=7)
    if result.weekday() == 5:
        result += timedelta(days=2)
    if result.weekday() == 6:
        result += timedelta(days=1)
    return result
