"""Дата перескладання (вимога Р-21)."""

from collections.abc import Iterable
from datetime import date, timedelta

from student_portal.exceptions import PortalError

MIN_DAYS_AFTER_EXAM = 7
SATURDAY = 5
ONE_DAY = timedelta(days=1)


class NoRetakeDateError(PortalError):
    """До кінця семестру немає дати, придатної для перескладання."""


def _is_working_day(day: date, holidays: frozenset[date]) -> bool:
    return day.weekday() < SATURDAY and day not in holidays


def retake_date(
    exam_date: date, semester_end: date, holidays: Iterable[date] = ()
) -> date:
    """Повертає дату перескладання за правилами Р-21.

    Не раніше ніж через 7 календарних днів після іспиту, у найближчий робочий
    день (не субота, не неділя, не свято), не пізніше останнього дня семестру.

    Raises:
        NoRetakeDateError: такої дати до кінця семестру немає.
    """
    days_off = frozenset(holidays)
    result = exam_date + timedelta(days=MIN_DAYS_AFTER_EXAM)
    while not _is_working_day(result, days_off):
        result += ONE_DAY
    if result > semester_end:
        raise NoRetakeDateError(
            f"немає дати перескладання до кінця семестру {semester_end:%d.%m.%Y}"
        )
    return result
