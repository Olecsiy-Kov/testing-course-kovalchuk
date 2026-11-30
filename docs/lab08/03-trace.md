# Розбір трасування

Тести, що виявляють дефекти, запущено без позначок xfail і з трасуванням:

```powershell
uv run pytest tests/lab08/test_ui.py --runxfail --tracing retain-on-failure --screenshot only-on-failure -k "cancel or ignores_case"
uv run playwright show-trace test-results/tests-lab08-test-ui-py-test-delete-cancel-sends-no-request-chromium/trace.zip
```

Розібрано тест `test_delete_cancel_sends_no_request` (дефект [#53](https://github.com/Olecsiy-Kov/testing-course-kovalchuk/issues/53)). Переглядач показує 14 дій тесту: вхід, `wait_loaded`, додавання студента «Видаленко Тест», клік «Видалити» в його рядку, `Dismiss dialog` (відповідь «Скасувати»), контрольний `Evaluate`.

## Дія, після якої стан розійшовся зі специфікацією

Клік «Видалити» (вкладка **Before** / **Action**): рядок «Видаленко Тест» ще в таблиці, «Усього: 6», повідомлення «Студента додано: Видаленко Тест». Внизу — мережеві запити до цієї миті: сторінка, `style.css`, `app.js`, `GET me`, `GET students`, `POST students → 201`.

![Клік «Видалити» у переглядачі трасування](img/trace-network.png)

## Після відповіді «Скасувати»

Дія `Evaluate`, вкладка **After**: рядка «Видаленко Тест» у таблиці вже немає, з'явилось повідомлення «Студента видалено», лічильник лишився «Усього: 6» (заодно видно дефект [#54](https://github.com/Olecsiy-Kov/testing-course-kovalchuk/issues/54)). На вкладці **Network** — 8 запитів, серед яких `DELETE /api/students/{id}` зі статусом 204, надісланий одразу після `Dismiss dialog`. Отже, розбіжність виникла на кроці відповіді на `confirm`: діалог закрито кнопкою «Скасувати», а сторінка все одно надіслала запит на видалення. У коді (`removeStudent` в `app.js`) результат `confirm(...)` не перевіряється.

![Стан сторінки після «Скасувати»: рядок зник](img/trace-after-dismiss.png)

Додатково переглядач зберігає для кожної дії DOM-знімки «до» і «після» (на них можна інспектувати елементи), консоль браузера, вихідний код тесту з позначкою рядка і повний журнал запитів з тілами відповідей. Тому відмову в CI можна розібрати без повторного запуску. Для цього крок CI зберігає `app/test-results/` як артефакт `playwright-traces`, якщо тести впали.
