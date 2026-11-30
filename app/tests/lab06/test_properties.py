"""Властивості Р-21 (retake_date) і Р-17 (scholarship), перевірені Hypothesis."""

from datetime import date, timedelta

import pytest
from hypothesis import assume, example, given
from hypothesis import strategies as st

from student_portal.grades import Grade
from student_portal.people import Funding, Student
from student_portal.retake import NoRetakeDateError, retake_date
from student_portal.scholarship import Scholarship, scholarship

# --- Р-21 ------------------------------------------------------------------

exam_dates = st.dates(min_value=date(2026, 1, 1), max_value=date(2027, 12, 31))
offsets = st.integers(min_value=-5, max_value=60)  # кінець семестру відносно іспиту
holiday_offsets = st.frozensets(st.integers(min_value=0, max_value=40), max_size=12)


def holidays_from(exam: date, days: frozenset[int]) -> frozenset[date]:
    return frozenset(exam + timedelta(days=d) for d in days)


def reference_retake(exam: date, semester_end: date, holidays) -> date | None:
    """Еталон: простий перебір днів від «іспит + 7» до кінця семестру."""
    day = exam + timedelta(days=7)
    while day <= semester_end:
        if day.weekday() < 5 and day not in holidays:
            return day
        day += timedelta(days=1)
    return None


@given(exam_dates, offsets, holiday_offsets)
@example(date(2026, 12, 19), 6, frozenset())  # вихідні після останньої п'ятниці
def test_retake_matches_reference(exam, end_offset, holiday_days):
    # Arrange
    semester_end = exam + timedelta(days=end_offset)
    holidays = holidays_from(exam, holiday_days)
    expected = reference_retake(exam, semester_end, holidays)
    # Act / Assert
    if expected is None:
        with pytest.raises(NoRetakeDateError):
            retake_date(exam, semester_end, holidays)
    else:
        assert retake_date(exam, semester_end, holidays) == expected


@given(exam_dates, holiday_offsets, st.integers(min_value=0, max_value=30))
def test_longer_semester_does_not_change_existing_date(exam, holiday_days, extra):
    # Метаморфічна: подовження семестру не змінює вже знайдену дату
    holidays = holidays_from(exam, holiday_days)
    semester_end = exam + timedelta(days=60)
    first = retake_date(exam, semester_end, holidays)
    longer = retake_date(exam, semester_end + timedelta(days=extra), holidays)
    assert longer == first


@given(exam_dates, holiday_offsets, st.integers(min_value=0, max_value=60))
def test_holiday_outside_waiting_window_does_not_change_date(exam, holiday_days, h):
    # Метаморфічна: свято до «іспит + 7» або після знайденої дати нічого не змінює
    semester_end = exam + timedelta(days=90)
    holidays = holidays_from(exam, holiday_days)
    first = retake_date(exam, semester_end, holidays)
    extra = exam + timedelta(days=h)
    assume(extra < exam + timedelta(days=7) or extra > first)
    assert retake_date(exam, semester_end, holidays | {extra}) == first


@given(exam_dates, holiday_offsets)
def test_retake_is_working_day_at_least_a_week_later(exam, holiday_days):
    # Інваріант
    holidays = holidays_from(exam, holiday_days)
    result = retake_date(exam, exam + timedelta(days=90), holidays)
    assert result - exam >= timedelta(days=7)
    assert result.weekday() < 5
    assert result not in holidays


# --- Р-17 ------------------------------------------------------------------

RANK = {Scholarship.NONE: 0, Scholarship.REGULAR: 1, Scholarship.INCREASED: 2}
scores = st.integers(min_value=0, max_value=100)
fx_scores = st.integers(min_value=0, max_value=59)


def student_with(points, funding=Funding.BUDGET) -> Student:
    grades = [Grade(f"Дисципліна {i}", p) for i, p in enumerate(points)]
    return Student(1, "Олена", "Коваль", grades, funding=funding)


# Клас еквівалентності з таблиці рішень ЛР 3, правило П8: держзамовлення, є Fx,
# середній ≥ 90. Наївна стратегія «будь-які оцінки й одна Fx» потрапляє в нього
# надто рідко (див. docs/lab06/02-properties.md).
fx_and_high_average = (
    st.tuples(st.lists(st.integers(95, 100), min_size=5, max_size=12), fx_scores)
    .map(lambda t: [*t[0], t[1]])
    .filter(lambda p: sum(p) / len(p) >= 90)
)


@pytest.mark.xfail(strict=True, reason="відомий дефект #9")
@given(fx_and_high_average)
@example([100, 100, 100, 100, 59])  # ТВ-DT-07: знаходиться при кожному запуску
def test_student_with_fx_gets_no_scholarship(points):
    # Інваріант
    assert scholarship(student_with(points)) is Scholarship.NONE


@given(st.lists(scores, min_size=1, max_size=10), fx_scores)
def test_student_with_fx_and_average_below_90_gets_no_scholarship(points, fx):
    # Той самий інваріант для класів П6, П7 таблиці рішень, де дефекту немає
    all_points = [*points, fx]
    assume(sum(all_points) / len(all_points) < 90)
    assert scholarship(student_with(all_points)) is Scholarship.NONE


@given(st.lists(scores, min_size=1, max_size=10))
def test_contract_student_never_gets_scholarship(points):
    # Інваріант
    assert scholarship(student_with(points, Funding.CONTRACT)) is Scholarship.NONE


@given(st.lists(scores, min_size=1, max_size=10), st.integers(1, 100))
@example([74, 75], 1)  # середнє 74,5 → 75: межа звичайної стипендії
@example([89, 90], 1)  # 89,5 → 90: межа підвищеної
def test_improving_worst_grade_never_lowers_scholarship(points, bonus):
    # Монотонність
    worst = min(points)
    better = [*points]
    better[better.index(worst)] = min(100, worst + bonus)
    before = scholarship(student_with(points))
    after = scholarship(student_with(better))
    assert RANK[after] >= RANK[before]
