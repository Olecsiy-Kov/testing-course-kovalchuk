"""Дата перескладання (вимога Р-21)."""

from datetime import date, timedelta

from student_portal.exceptions import PortalError

MIN_DAYS_AFTER_EXAM = 7
SATURDAY = 5


class NoRetakeDateError(PortalError):
    """До кінця семестру немає дати, придатної для перескладання."""


def _is_working_day(day: date, holidays) -> bool:
    return day.weekday() < SATURDAY and day not in holidays


def retake_date(exam_date: date, semester_end: date, holidays=()) -> date:
    result = exam_date + timedelta(days=MIN_DAYS_AFTER_EXAM)
    while not _is_working_day(result, holidays):
        result += timedelta(days=1)
    if result > semester_end:
        raise NoRetakeDateError(
            f"немає дати перескладання до кінця семестру {semester_end:%d.%m.%Y}"
        )
    return result
