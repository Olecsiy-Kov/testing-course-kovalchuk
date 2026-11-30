# Сценарії Р-25

Тести: [app/tests/lab08/test_ui.py](../../app/tests/lab08/test_ui.py), Page Object: [pages/](../../app/tests/lab08/pages/) (`LoginPage`, `StudentsPage`, `StudentCard`). Playwright 1.64, Chromium, headless. Сервер API з вебінтерфейсом запускається фікстурою `base_url` на копії `data/group.json`, тож спільний для тестів. Кожен тест отримує новий контекст браузера (pytest-playwright), тому вхід — у фікстурах `as_admin`, `as_teacher`, `login`. Тести, що змінюють дані, створюють власних студентів з унікальним email (`unique_email`, `victim`, `fresh_student`) і відкривають їхні картки за email. Студентів з `data/group.json` не змінюють. Перевірки результату — лише `expect(...)` з повторами; `inner_text()` використано лише в `total_number()` **після** `wait_loaded()`, щоб запам'ятати початкове значення лічильника.

```text
$ uv run pytest tests/lab08/test_ui.py -rxX -q
19 passed, 8 xfailed
```

Page Object: локатори за роллю й підписом (`get_by_role("button", name="Увійти")`, `get_by_label("Пошук за прізвищем")`, `get_by_label("Прізвище", exact=True)` — без `exact` локатор знайшов би й «Пошук за прізвищем» і порушив би суворий режим). CSS — лише для рядків таблиць (`#students tr`, `#grades tr`), лічильника і полів картки без підписів. Класи сторінок не містять `expect` про результат сценарію, лише очікування готовності `wait_loaded()`.

| Правило Р-25 | Роль | Тест | Результат |
| --- | --- | --- | --- |
| Вхід, роль угорі, «Вийти» повертає до форми | адміністратор, викладач, студент | `test_login_shows_role_and_logout_returns_to_form[3]` | пройдено |
| Невідомий токен — «Невідомий токен» (alert), форма лишається | — | `test_unknown_token_shows_alert_and_keeps_form` | пройдено |
| Студент бачить лише власну картку без «До списку» | студент 1 | `test_student_sees_only_own_card_without_back_button` | пройдено |
| Лише адміністратор бачить форму «Новий студент» і «Видалити» | адміністратор, викладач | `test_admin_sees_add_form_and_delete_buttons`, `test_teacher_sees_list_without_add_form_and_delete` | пройдено |
| Таблиця: ПІБ, Email, «Усього: N» | викладач | `test_list_shows_columns_and_total` | пройдено |
| Середній бал «-» без оцінок | викладач | `test_student_without_grades_has_dash` | пройдено |
| Середній бал з однією цифрою після коми («92,5», «82,0») | викладач | `test_average_has_one_decimal_with_comma[2]` | **дефект [#50](https://github.com/Olecsiy-Kov/testing-course-kovalchuk/issues/50)** |
| Пошук за частиною прізвища | викладач | `test_search_by_part_of_last_name` | пройдено |
| Пошук без урахування регістру | викладач | `test_search_ignores_case` | **дефект [#51](https://github.com/Olecsiy-Kov/testing-course-kovalchuk/issues/51)** |
| «Нікого не знайдено» | викладач | `test_search_nothing_found` | пройдено |
| Додавання: рядок, повідомлення, поля очищено, «Усього» + 1 | адміністратор | `test_add_student_success` | пройдено |
| Дублікат email в іншому регістрі: повідомлення, таблиця не змінюється | адміністратор | `test_add_duplicate_email_shows_error_and_keeps_table` | пройдено |
| …введені дані лишаються в полях (обидва види помилок) | адміністратор | `test_add_duplicate_email_keeps_entered_data`, `test_add_invalid_data_shows_error_and_keeps_entered_data` | **дефект [#52](https://github.com/Olecsiy-Kov/testing-course-kovalchuk/issues/52)** |
| Видалення «OK»: текст підтвердження, рядок зникає, «Студента видалено» | адміністратор | `test_delete_ok_removes_row_and_shows_message` | пройдено |
| …«Усього» − 1 | адміністратор | `test_delete_ok_decrements_total` | **дефект [#54](https://github.com/Olecsiy-Kov/testing-course-kovalchuk/issues/54)** |
| Видалення «Скасувати»: запиту немає, нічого не змінюється | адміністратор | `test_delete_cancel_sends_no_request` | **дефект [#53](https://github.com/Olecsiy-Kov/testing-course-kovalchuk/issues/53)** |
| Картка: ім'я, середній бал, оцінки з ECTS і датою, «До списку» | викладач | `test_card_shows_name_average_and_grades` | пройдено |
| Лише викладач бачить «Нова оцінка» | адміністратор (студент — у тесті студента) | `test_admin_does_not_see_grade_form` | пройдено |
| Нова оцінка: рядок з літерою, середній оновлено, «Оцінку виставлено» | викладач | `test_teacher_adds_grade_and_average_updates` | пройдено |
| Бали поза 0–100 — «Помилка: бали від 0 до 100» | викладач | `test_score_out_of_range_shows_error[101, -1]` | пройдено |
| Список після повернення з картки актуальний | викладач | `test_list_is_current_after_returning_from_card` | **дефект [#55](https://github.com/Olecsiy-Kov/testing-course-kovalchuk/issues/55)** |

Бал 0 через вебінтерфейс теж дає «Помилка: бали від 0 до 100». Це наслідок дефекту API [#43](https://github.com/Olecsiy-Kov/testing-course-kovalchuk/issues/43), а не окремий дефект інтерфейсу.

**Тривалість.** Кожен тест з `xfail` чекає тайм-ауту `expect` (5 с), перш ніж зафіксувати відмову, тому 8 таких тестів додають ~40 с. Скоротити можна так: зменшити тайм-аут для позначених тестів (`expect(...).to_have_text(..., timeout=1000)` або `expect.set_options(timeout=...)` у фікстурі); запускати E2E паралельно (`pytest-xdist`, сервер на воркер); або винести набір E2E в окреме завдання CI, щоб він не затримував швидкі модульні тести.
