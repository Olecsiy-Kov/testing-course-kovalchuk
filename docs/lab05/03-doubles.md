# Тестові дублери для Р-20

Файл: [app/tests/lab05/test_reminders_doubles.py](../../app/tests/lab05/test_reminders_doubles.py). Дату розсилки передано параметром `today=date(2026, 11, 30)`, тож тести не залежать від поточного дня (очікуваний строк — 30.12.2026).

| Тест | Залежність | Вид дублера | Що перевіряє: стан чи поведінку | Чому саме цей вид | Пункт Р-20 |
| --- | --- | --- | --- | --- | --- |
| `test_debtor_letter_has_subject_and_deadline_30_days_later` | Mailer | Фейк `FakeMailer` | Стан: вміст `outbox` | Читабельно, перевіряє результат, а не спосіб виклику; не залежить від бібліотеки дублерів | 2 (тема, дата) |
| `test_debtor_with_two_fx_gets_exactly_one_letter` | Mailer | Фейк | Стан: кількість листів | Важлива кількість результатів, а не аргументи викликів | 2 (один лист) — **xfail #27** |
| `test_letter_lists_all_fx_courses_in_alphabetical_order` | Mailer | Фейк | Стан: текст листа | Перевірка вмісту зручніша на зібраному листі | 2 (перелік, порядок) — **xfail #27** |
| `test_fx_courses_follow_ukrainian_alphabet` | — | Без дублера (`debt_courses`) | Стан: порядок | Чиста функція, залежностей немає | 2 (алфавітний порядок) — **xfail #30** |
| `test_only_fx_courses_are_listed` | Mailer | Фейк | Стан: текст листів | — | 2 |
| `test_report_lists_sent_addresses` | Mailer | Фейк | Стан: `ReminderReport` | Звіт — результат функції | 4 |
| `test_mailer_called_once_with_debtor_address_and_subject` | Mailer | Mock, `create_autospec(Mailer, instance=True)` | Поведінка: `assert_called_once`, `call_args` | Перевіряється саме взаємодія з поштою; автоспецифікація ловить виклик неіснуючого методу чи неправильну кількість аргументів | 1, 2 |
| `test_no_reminder_is_sent[on-leave, expelled, graduated, no-email, no-fx-60-is-E]` | Mailer | Mock з автоспецифікацією | Поведінка: `assert_not_called` | «Не надіслано» — це відсутність взаємодії; з фейком довелося б перевіряти порожній список, але mock дає точніше повідомлення про те, з якими аргументами був зайвий виклик | 1 — **xfail #28** для on-leave і graduated |
| `test_mailing_continues_after_send_failure` | Mailer | Mock з `side_effect=[ConnectionError(…), None]` | Поведінка і стан: `call_count == 2`, `report.failed`, `report.sent` | Збій потрібен у конкретному виклику; `side_effect` зі списком задає послідовність відповідей | 3, 4 — **xfail #29** |
| `test_smtp_mailer_connects_to_host_and_port_with_starttls` | `smtplib.SMTP` | Заглушка-шпигун: `mocker.patch("student_portal.reminders.SMTP", autospec=True)` | Поведінка: аргументи конструктора, `starttls`, `send_message` | Справжнє мережеве з'єднання в модульному тесті неприпустиме | Специфікація `SmtpMailer` |
| `test_smtp_mailer_logs_in_after_starttls_with_credentials` | SMTP | Той самий | Поведінка: `login(user, password)` і **порядок** `starttls → login → send_message` через `method_calls` | Порядок викликів — суть безпеки: вхід до шифрування передав би пароль відкритим текстом | те саме |
| `test_smtp_mailer_without_username_does_not_log_in` | SMTP | Той самий | Поведінка: `login.assert_not_called()` | — | те саме |
| `test_smtp_mailer_message_headers_and_body` | SMTP | Той самий | Стан аргументу: заголовки `From`, `To`, `Subject` і текст листа, переданого в `send_message` | Лист будується всередині `send`, доступний лише як аргумент виклику | те саме |
| `test_default_port_is_587` | SMTP | Той самий | Поведінка: `call("smtp…", 587, timeout=10)` | — | те саме |

## Підміна SMTP: чому `mocker.patch("smtplib.SMTP")` не працює

`reminders.py` імпортує клас так: `from smtplib import SMTP`. Під час імпорту модуля ім'я `SMTP` копіюється в простір імен `student_portal.reminders` і посилається на справжній клас. `mocker.patch("smtplib.SMTP")` замінює атрибут модуля `smtplib`, але `SmtpMailer.send` шукає `SMTP` у своєму модулі й бере старе посилання на справжній клас. Експеримент:

```text
def test_patch_in_wrong_place(mocker):
    fake = mocker.patch("smtplib.SMTP")
    SmtpMailer("smtp.invalid", port=2525).send("a@example.edu", "s", "b")
    fake.assert_called_once()

E       socket.gaierror: [Errno 11001] getaddrinfo failed
FAILED ::test_patch_in_wrong_place - socket.gaierror: [Errno 11001] getaddrin...
```

`socket.gaierror` означає, що код справді пробував розв'язати ім'я `smtp.invalid` і з'єднатися з сервером. Правильно підміняти там, де ім'я **шукають**: `mocker.patch("student_portal.reminders.SMTP", autospec=True)`. Якби модуль робив `import smtplib` і викликав `smtplib.SMTP(...)`, підміна `smtplib.SMTP` спрацювала б.

## Знайдені дефекти

| Issue | Дефект | Тест |
| --- | --- | --- |
| [#27](https://github.com/Olecsiy-Kov/testing-course-kovalchuk/issues/27) | Окремий лист на кожну дисципліну замість одного | `test_debtor_with_two_fx_gets_exactly_one_letter`, `test_letter_lists_all_fx_courses_in_alphabetical_order` |
| [#28](https://github.com/Olecsiy-Kov/testing-course-kovalchuk/issues/28) | Нагадування студентам в академвідпустці й випускникам | `test_no_reminder_is_sent[on-leave]`, `[graduated]` |
| [#29](https://github.com/Olecsiy-Kov/testing-course-kovalchuk/issues/29) | Збій одного листа зупиняє розсилку, `failed` порожній | `test_mailing_continues_after_send_failure` |
| [#30](https://github.com/Olecsiy-Kov/testing-course-kovalchuk/issues/30) | Порядок дисциплін за Unicode, а не за абеткою | `test_fx_courses_follow_ukrainian_alphabet` |

`SmtpMailer` відповідає специфікації: з'єднання з указаними хостом і портом (за замовчуванням 587), `starttls()` перед входом, вхід лише за наявності імені користувача.
