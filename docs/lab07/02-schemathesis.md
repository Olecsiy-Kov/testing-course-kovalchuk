# Schemathesis

API запущено командою `uv run student-portal-api` (порт 8765), Schemathesis 4.33:

```powershell
uv run schemathesis run http://127.0.0.1:8765/openapi.json -H "Authorization: Bearer admin-token" --max-examples 50
uv run schemathesis run http://127.0.0.1:8765/openapi.json -H "Authorization: Bearer teacher-token" --max-examples 50
```

| Роль | Згенеровано випадків | Унікальних знахідок | Фази |
| --- | --- | --- | --- |
| admin-token | 482 | 6 (ST103 ×3, ST205 ×2, ST202 ×1) | Coverage, Fuzzing, Stateful — є знахідки |
| teacher-token | 651 | 5 (ST103 ×3, ST205 ×2) | Stateful — без знахідок |

| Код перевірки | Запит | Що сталося | Класифікація | Дія |
| --- | --- | --- | --- | --- |
| ST103 | `POST /api/students`, `PUT /api/students/{id}`, `POST /api/grades` | Тіло, що не є JSON (наприклад, байти `Xl��`), дає **400** «There was an error parsing the body», а схема документує лише 201/401/403/409/422 | Особливість фреймворку: FastAPI сам відповідає 400 на нерозбірне тіло й не додає 400 до схеми | Не дефект за Р-23 (Р-23 не описує нерозбірні тіла). Варто описати 400 у `responses` |
| ST205 | `OPTIONS /api/students`, `OPTIONS /api/students/{id}` | 405 із заголовком `Allow: GET`, хоча ресурс підтримує ще POST / PUT, DELETE | Особливість фреймворку: Starlette для 405 підставляє лише метод першого маршруту | Не дефект Р-23; на поведінку клієнтів не впливає |
| ST202 | `POST /api/students` | Email `=q@rh.r0wmi3fh.test` відповідає `format: email` у схемі, але відхилений з 422: «special-use or reserved name» | Невідповідність схеми й реалізації: бібліотека email-validator суворіша за формат email в OpenAPI (домени `.test`, `.example` зарезервовані RFC 2606) | Не дефект Р-23 («правильна адреса електронної пошти»), але схема OpenAPI неточна |
| Попередження 401/403 | `POST /api/grades` (admin), `POST /api/students` і `DELETE /api/students/{id}` (teacher) | Лише 403 | Наслідок налаштування запуску: у ролі немає прав на ці операції за Р-23 | Тому запуск — з двома ролями |

## Порівняння схеми OpenAPI зі специфікацією Р-23

Статичний аналіз `/openapi.json`:

- `GradeIn.score`: `minimum: 1`, а Р-23 вимагає 0–100 включно — дефект [#43](https://github.com/Olecsiy-Kov/testing-course-kovalchuk/issues/43);
- DELETE документує 404, але не повертає його — дефект [#42](https://github.com/Olecsiy-Kov/testing-course-kovalchuk/issues/42);
- права ролей у схемі не описано (лише «401/403 можливі»), тож PUT для викладача (#44) і доступ до чужих оцінок (#45) зі схеми не видно.

**Чому Schemathesis не знаходить розбіжностей з Р-23.** Схему OpenAPI FastAPI генерує з того самого коду: `Field(ge=1)` стає `minimum: 1` у схемі, і запит з 0 Schemathesis вважає **недопустимим** за схемою, тож відповідь 422 для нього «правильна». Schemathesis перевіряє узгодженість коду **зі схемою**. Якщо схема відтворює помилку коду, перевірка проходить. Розбіжність із вимогами знаходить лише тест, побудований від специфікації (як `test_valid_score_gives_201_and_ects[0-Fx]`), або людина, що порівнює схему з Р-23. Так само Schemathesis не знає ролей: для нього 403 викладача на DELETE і 200 викладача на PUT однаково допустимі коди.
