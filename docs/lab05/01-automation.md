# Автоматизація тестових випадків ЛР 3

Файл: [app/tests/lab05/test_lab03_cases.py](../../app/tests/lab05/test_lab03_cases.py). Одна техніка — один параметризований тест; ідентифікатори наборів даних — ідентифікатори тестових випадків ЛР 3. Кожна функція має структуру Arrange-Act-Assert. Тести недопустимих переходів перевіряють і виняток, і те, що статус та оцінки не змінились.

```text
$ uv run pytest tests/lab05/test_lab03_cases.py -rxX -q
.....xx...xx...x.......x............x.......x.......x..x
XFAIL …test_correction_within_period_changes_only_score[ТВ-BVA-08] - відомий дефект #6
XFAIL …test_invalid_correction_is_rejected[ТВ-EP-02] - відомий дефект #5
XFAIL …test_invalid_correction_is_rejected[ТВ-EP-06] - відомий дефект #7
XFAIL …test_invalid_correction_is_rejected[ТВ-EP-07] - відомий дефект #8
XFAIL …test_invalid_correction_is_rejected[ТВ-BVA-05] - відомий дефект #5
XFAIL …test_scholarship_decision_table[ТВ-DT-07-П8] - відомий дефект #9
XFAIL …test_scholarship_for_expelled_student_is_none - відомий дефект #21 (питання до замовника)
XFAIL …test_invalid_transition_changes_nothing[ТВ-ST-08] - відомий дефект #10
XFAIL …test_invalid_transition_changes_nothing[ТВ-ST-16] - відомий дефект #11
XFAIL …test_invalid_transition_changes_nothing[ТВ-ST-19] - відомий дефект #10
46 passed, 10 xfailed
```

**xfailed = 10** — стільки ж, скільки тестів зі статусом «Не пройдено» в ЛР 3.

## Відповідність тестових випадків ЛР 3 і тестів

| Тестовий випадок ЛР 3 | Тест pytest | Результат | Issue |
| --- | --- | --- | --- |
| ТВ-EP-01 | `test_correction_within_period_changes_only_score[ТВ-EP-01]` | passed | — |
| ТВ-EP-02 | `test_invalid_correction_is_rejected[ТВ-EP-02]` | xfailed | #5 |
| ТВ-EP-03 | `test_invalid_correction_is_rejected[ТВ-EP-03]` | passed | — |
| ТВ-EP-04 | `test_invalid_correction_is_rejected[ТВ-EP-04]` | passed | — |
| ТВ-EP-05 | `test_invalid_correction_is_rejected[ТВ-EP-05]` | passed | — |
| ТВ-EP-06 | `test_invalid_correction_is_rejected[ТВ-EP-06]` | xfailed | #7 |
| ТВ-EP-07 | `test_invalid_correction_is_rejected[ТВ-EP-07]` | xfailed | #8 |
| ТВ-EP-08 | `test_invalid_correction_is_rejected[ТВ-EP-08]` | passed | — |
| ТВ-BVA-01 | `test_invalid_correction_is_rejected[ТВ-BVA-01]` | passed | — |
| ТВ-BVA-02 | `test_correction_within_period_changes_only_score[ТВ-BVA-02]` | passed | — |
| ТВ-BVA-03 | `test_correction_within_period_changes_only_score[ТВ-BVA-03]` | passed | — |
| ТВ-BVA-04 | `test_invalid_correction_is_rejected[ТВ-BVA-04]` | passed | — |
| ТВ-BVA-05 | `test_invalid_correction_is_rejected[ТВ-BVA-05]` | xfailed | #5 |
| ТВ-BVA-06 | `test_correction_within_period_changes_only_score[ТВ-BVA-06]` | passed | — |
| ТВ-BVA-07 | `test_correction_within_period_changes_only_score[ТВ-BVA-07]` | passed | — |
| ТВ-BVA-08 | `test_correction_within_period_changes_only_score[ТВ-BVA-08]` | xfailed | #6 |
| ТВ-BVA-09 | `test_invalid_correction_is_rejected[ТВ-BVA-09]` | passed | — |
| ТВ-DT-01…06 | `test_scholarship_decision_table[ТВ-DT-01-П1…ТВ-DT-06-П7]` | passed | — |
| ТВ-DT-07 | `test_scholarship_decision_table[ТВ-DT-07-П8]` | xfailed | #9 |
| ТВ-DT-08…19 | `test_scholarship_decision_table[ТВ-DT-08-П9…ТВ-DT-19-E-not-Fx]` | passed | — |
| ТВ-DT-20 | `test_scholarship_for_expelled_student_is_none` | xfailed | #21 (питання) |
| ТВ-ST-01 | `test_all_valid_transitions_in_one_sequence` | passed | — |
| ТВ-ST-02 | `test_graduate_with_fx_is_rejected` | passed | — |
| ТВ-ST-03…07 | `test_invalid_transition_changes_nothing[ТВ-ST-03…07]` | passed | — |
| ТВ-ST-08 | `test_invalid_transition_changes_nothing[ТВ-ST-08]` | xfailed | #10 |
| ТВ-ST-09…15 | `test_invalid_transition_changes_nothing[ТВ-ST-09…15]` | passed | — |
| ТВ-ST-16 | `test_invalid_transition_changes_nothing[ТВ-ST-16]` | xfailed | #11 |
| ТВ-ST-17, 18 | `test_invalid_transition_changes_nothing[ТВ-ST-17, 18]` | passed | — |
| ТВ-ST-19 | `test_invalid_transition_changes_nothing[ТВ-ST-19]` | xfailed | #10 |

**Чому `xfail(strict=True)`, а не `skip`.** `skip` не виконує тест, тому про виправлення дефекту ніхто не дізнається, а тест так і лишиться вимкненим. `xfail` виконує тест і очікує відмови. Зі `strict=True` несподіваний успіх (XPASS) — це помилка, і CI стане червоним. Розробник, що виправив дефект, мусить прибрати мітку й закрити issue. Тест ТВ-DT-20 позначено як очікувану відмову з посиланням на питання #21: якщо замовник відповість, що стипендія для відрахованих можлива, тест треба буде переписати, а не просто зняти мітку.
