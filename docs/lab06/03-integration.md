# Інтеграційні тести Р-22 на PostgreSQL

Файли: [conftest.py](../../app/tests/lab06/conftest.py), [test_repository_pg.py](../../app/tests/lab06/test_repository_pg.py), [test_repository_properties.py](../../app/tests/lab06/test_repository_properties.py). Образ `postgres:18-alpine` (версію зафіксовано), Testcontainers 4.15, psycopg 3. Локально — Docker Desktop, у CI — Docker раннера `ubuntu-latest`. Якщо Docker недоступний, тести пропускаються з причиною.

## Фікстури

- `database_url`, `scope="session"`: **один контейнер на весь запуск.** Старт PostgreSQL займає кілька секунд, а тестів понад двадцять. Контейнер на тест зробив би набір у десятки разів повільнішим, а ізоляцію дає транзакція.
- `connection`: `psycopg.connect(...)` і `connection.transaction(force_rollback=True)` — **одна транзакція на тест.** Усе, що зробив тест (схема, студенти, оцінки), відкочується навіть після успішного тесту, тож наступний тест бачить порожню базу, а порядок тестів не важливий. Блоки `connection.transaction()` усередині репозиторію стають точками збереження цієї транзакції.
- Якщо прибрати відкат, дані тестів накопичувались би: `test_duplicate_id…` чи пошук «знаходили» б студентів з попередніх тестів, і результат залежав би від порядку запуску.
- Властивості в `test_repository_properties.py` відкочують **кожен приклад** окремою точкою збереження (`transaction(force_rollback=True)` всередині тесту). Лише після цього вимкнено `HealthCheck.function_scoped_fixture`: фікстура з'єднання спільна для прикладів, але стан між ними не протікає.

## Тести за пунктами Р-22

| Пункт Р-22 | Тест | Техніка | Результат | Issue | Чи знайшов би тест на фейку бази даних |
| --- | --- | --- | --- | --- | --- |
| `create_schema` | `test_create_schema_is_idempotent` | — | passed | — | Ні сенсу: у фейку немає схеми |
| `add` + `get`: студент повертається рівним | `test_added_student_is_returned_equal`, `test_student_without_email_and_grades` | Класи: з email/без, з оцінками/без, усі поля Funding/Status | passed | — | Частково: фейк не перевірить перетворення типів (`date`, `TEXT` ↔ enum) |
| `get`: оцінки за датою | `test_get_returns_grades_ordered_by_date` | Дані не в порядку дат | passed | — | Так, якщо фейк сортує |
| `get`: неіснуючий студент | `test_get_missing_student_raises` | Недопустимий клас id | passed | — | Так |
| `add`: повторний id → `DuplicateStudentError` | `test_duplicate_id_raises_duplicate_student_error` | Недопустимий клас | **xfailed** | [#36](https://github.com/Olecsiy-Kov/testing-course-kovalchuk/issues/36) | Ні: у фейку перевірку дубліката пише сам автор фейку, а не обмеження `PRIMARY KEY` |
| `add`: після дубліката вміст не змінився, репозиторій працює | `test_repository_is_usable_after_duplicate_id` | — | **xfailed** | #36 | **Ні**: `InFailedSqlTransaction` — поведінка транзакцій PostgreSQL. У словника й навіть у SQLite з autocommit транзакцію «зламати» не можна |
| `add_grade` | `test_add_grade_appends_grade` | — | passed | — | Так |
| `add_grade`: неіснуючий студент | `test_add_grade_to_missing_student_raises_and_keeps_repository_usable` | Недопустимий клас | passed | — | Частково: `ForeignKeyViolation` дає саме база даних |
| `find`: точний регістр, середина прізвища, неіснуюче | `test_find_by_last_name[exact-case, middle, not-found]` | Класи еквівалентності запиту | passed | — | Так |
| `find`: пробіли на початку і в кінці | `[spaces-trimmed]` | Граничне значення (запит з пробілами) | passed | — | Так |
| `find`: порожній запит → усі | `[empty-returns-all, spaces-only-all]` | Граничне значення (довжина 0) | passed | — | Так |
| `find`: без урахування регістру, кирилиця | `[lowercase-cyrillic, uppercase-cyrillic]` | Клас «інший регістр» | **xfailed** | [#37](https://github.com/Olecsiy-Kov/testing-course-kovalchuk/issues/37) | **Ні**, якщо фейк шукає через Python `casefold()` чи `lower()`: він знайшов би студента, і тест пройшов би. Дефект — у `LIKE` замість `ILIKE`, тобто в SQL |
| `find`: `%` і `_` буквально | `[percent-literal, underscore-literal]` | Клас «спецсимволи шаблону» | **xfailed** | [#38](https://github.com/Olecsiy-Kov/testing-course-kovalchuk/issues/38) | **Ні**: у Python `in` немає шаблонів `%`/`_`, фейк шукав би буквально і «пройшов» |
| `find`: порядок за українською абеткою, Ґ, Є, І, Ї | `test_find_orders_by_ukrainian_alphabet` | Граничні літери абетки | **xfailed** | [#39](https://github.com/Olecsiy-Kov/testing-course-kovalchuk/issues/39) | **Ні**: результат залежить від правила сортування бази. Фейк з Python `sorted` дав би порядок за кодами, тобто тест упав би з іншої причини, а виправлений `COLLATE` у SQL фейк не перевірить зовсім |
| `find`: однакові прізвища — за ім'ям | `test_find_orders_same_last_name_by_first_name` | — | **xfailed** | #39 (І перед А) | Те саме |
| Студент повертається рівним (довільні дані) | `test_student_survives_round_trip` (Hypothesis, 60 прикладів) | Зворотне перетворення | passed | — | Частково |
| Множина знайдених = фільтр на Python | `test_find_matches_python_filter` (Hypothesis, 60 прикладів) | Еталон (з урахуванням регістру, як зараз працює `find`) | passed | — | — |

**Порядок сортування** (контрольне запитання 11). База в контейнері створюється з `datcollate = en_US.utf8`, провайдер `libc`. В Alpine це бібліотека musl, яка не реалізує правил сортування для мов, тому `ORDER BY` дає порядок за кодами Unicode: `['Євтушенко', 'Іваненко', 'Їжак', 'Андрієнко', 'Гнатюк', 'Яковенко', 'Ґудзь']`. На образі `postgres:18` (Debian, glibc) той самий запит дав би інший порядок, тому тест сортування може залежати від образу. Надійне виправлення — явний `COLLATE "uk-UA-x-icu"` (ICU не залежить від системної бібліотеки).

## Дані, яких база даних не приймає

Властивість зворотного перетворення з необмеженою стратегією `st.text()` знайшла:

```text
psycopg.DataError: PostgreSQL text fields cannot contain NUL (0x00) bytes
```

Специфікація Р-22 не визначає, які символи допустимі в імені, прізвищі й назві дисципліни. Рішення: **прогалина у вимогах**, а не дефект репозиторію. NUL не може з'явитися у введенні з консолі чи вебформи. Стратегію обмежено `blacklist_characters="\x00"` з коментарем у коді. Питання до замовника: чи потрібна валідація імен на рівні `Student` (заборонені символи, довжина), щоб такі дані відхилялись раніше, ніж дійдуть до бази.
