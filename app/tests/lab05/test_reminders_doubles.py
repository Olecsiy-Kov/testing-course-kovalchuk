"""Р-20: нагадування про академічну заборгованість, перевірені тестовими дублерами.

Жоден тест не надсилає справжніх листів: поштовий сервер замінено фейком
(FakeMailer), mock-об'єктом з автоспецифікацією протоколу Mailer або підмінним
класом SMTP у модулі reminders.
"""

from datetime import date
from unittest.mock import call, create_autospec

import pytest

from student_portal.grades import Grade
from student_portal.group import Group
from student_portal.people import Student
from student_portal.reminders import (
    SUBJECT,
    Mailer,
    SmtpMailer,
    debt_courses,
    send_debt_reminders,
)
from student_portal.status import Status

TODAY = date(2026, 11, 30)
DEADLINE = "30.12.2026"  # 30 календарних днів від дня розсилки


def known_defect(issue: str):
    return pytest.mark.xfail(strict=True, reason=f"відомий дефект {issue}")


class FakeMailer:
    """Фейк: справжня, але спрощена реалізація Mailer, що складає листи в outbox."""

    def __init__(self):
        self.outbox: list[tuple[str, str, str]] = []

    def send(self, to: str, subject: str, body: str) -> None:
        self.outbox.append((to, subject, body))


def debtor(sid=1, email="m.bondar@example.edu", courses=("Python",), **kwargs):
    grades = [Grade(c, 45) for c in courses]
    return Student(sid, "Максим", "Бондар", grades, email, **kwargs)


def group_of(*students: Student) -> Group:
    group = Group("КН-11")
    for s in students:
        group.add(s)
    return group


# --- Фейк: «щасливий шлях», перевірка стану (вмісту outbox) ------------------


def test_debtor_letter_has_subject_and_deadline_30_days_later():
    # Arrange
    mailer = FakeMailer()
    group = group_of(debtor())
    # Act
    send_debt_reminders(group, mailer, today=TODAY)
    # Assert
    [(to, subject, body)] = mailer.outbox
    assert (to, subject) == ("m.bondar@example.edu", "Академічна заборгованість")
    assert "Python" in body
    assert DEADLINE in body


@known_defect("#27")
def test_debtor_with_two_fx_gets_exactly_one_letter():
    # Arrange
    mailer = FakeMailer()
    group = group_of(debtor(courses=("Python", "Бази даних")))
    # Act
    send_debt_reminders(group, mailer, today=TODAY)
    # Assert
    assert len(mailer.outbox) == 1


@known_defect("#27")
def test_letter_lists_all_fx_courses_in_alphabetical_order():
    # Arrange
    mailer = FakeMailer()
    group = group_of(debtor(courses=("Бази даних", "Алгоритми", "Мережі")))
    # Act
    send_debt_reminders(group, mailer, today=TODAY)
    # Assert
    [(_, _, body)] = mailer.outbox
    assert "Алгоритми, Бази даних, Мережі" in body


@known_defect("#30")
def test_fx_courses_follow_ukrainian_alphabet():
    # Arrange: І, Ґ, Є стоять у Unicode не там, де в абетці
    student = debtor(courses=("Історія", "Алгебра", "Ґрунтознавство", "Економіка"))
    # Act
    courses = debt_courses(student)
    # Assert
    assert courses == ["Алгебра", "Ґрунтознавство", "Економіка", "Історія"]


def test_only_fx_courses_are_listed():
    # Arrange
    mailer = FakeMailer()
    student = debtor(courses=("Python",))
    student.add_grade(Grade("Бази даних", 90))
    # Act
    send_debt_reminders(group_of(student), mailer, today=TODAY)
    # Assert
    bodies = " ".join(body for _, _, body in mailer.outbox)
    assert "Python" in bodies
    assert "Бази даних" not in bodies


def test_report_lists_sent_addresses():
    # Arrange
    mailer = FakeMailer()
    group = group_of(debtor(1, "a@example.edu"), debtor(2, "b@example.edu"))
    # Act
    report = send_debt_reminders(group, mailer, today=TODAY)
    # Assert
    assert report.sent == ["a@example.edu", "b@example.edu"]
    assert report.failed == []


# --- Mock-об'єкт з автоспецифікацією: перевірка поведінки (викликів) --------


def test_mailer_called_once_with_debtor_address_and_subject():
    # Arrange
    mailer = create_autospec(Mailer, instance=True)
    # Act
    send_debt_reminders(group_of(debtor()), mailer, today=TODAY)
    # Assert
    mailer.send.assert_called_once()
    to, subject, body = mailer.send.call_args.args
    assert (to, subject) == ("m.bondar@example.edu", SUBJECT)
    assert DEADLINE in body


@pytest.mark.parametrize(
    "student",
    [
        pytest.param(
            debtor(status=Status.ON_LEAVE), id="on-leave", marks=known_defect("#28")
        ),
        pytest.param(debtor(status=Status.EXPELLED), id="expelled"),
        pytest.param(
            debtor(status=Status.GRADUATED), id="graduated", marks=known_defect("#28")
        ),
        pytest.param(debtor(email=None), id="no-email"),
        pytest.param(
            Student(1, "Олена", "Коваль", [Grade("Python", 60)], "o@example.edu"),
            id="no-fx-60-is-E",
        ),
    ],
)
def test_no_reminder_is_sent(student):
    # Arrange
    mailer = create_autospec(Mailer, instance=True)
    # Act
    report = send_debt_reminders(group_of(student), mailer, today=TODAY)
    # Assert
    mailer.send.assert_not_called()
    assert report.sent == []


# --- side_effect: збій поштового сервера -------------------------------------


@known_defect("#29")
def test_mailing_continues_after_send_failure():
    # Arrange
    mailer = create_autospec(Mailer, instance=True)
    mailer.send.side_effect = [ConnectionError("сервер недоступний"), None]
    group = group_of(debtor(1, "a@example.edu"), debtor(2, "b@example.edu"))
    # Act
    report = send_debt_reminders(group, mailer, today=TODAY)
    # Assert
    assert mailer.send.call_count == 2
    assert report.failed == ["a@example.edu"]
    assert report.sent == ["b@example.edu"]


# --- Підміна SMTP у модулі reminders (pytest-mock) -------------------------


@pytest.fixture
def smtp(mocker):
    """Підміняє SMTP там, де його шукає код.

    reminders.py робить `from smtplib import SMTP`, тому ім'я SMTP живе в модулі
    student_portal.reminders; підміна smtplib.SMTP його не зачепить.
    """
    smtp_class = mocker.patch("student_portal.reminders.SMTP", autospec=True)
    return smtp_class, smtp_class.return_value.__enter__.return_value


def test_smtp_mailer_connects_to_host_and_port_with_starttls(smtp):
    # Arrange
    smtp_class, connection = smtp
    mailer = SmtpMailer("smtp.vnu.example.edu", port=2525)
    # Act
    mailer.send("a@example.edu", SUBJECT, "текст")
    # Assert
    assert smtp_class.call_args.args[:2] == ("smtp.vnu.example.edu", 2525)
    connection.starttls.assert_called_once()
    connection.send_message.assert_called_once()


def test_smtp_mailer_logs_in_after_starttls_with_credentials(smtp):
    # Arrange
    _, connection = smtp
    mailer = SmtpMailer(
        "smtp.vnu.example.edu",
        username="dekanat",
        password="pw",  # noqa: S106 - тестові дані для підмінного SMTP, не секрет
    )
    # Act
    mailer.send("a@example.edu", SUBJECT, "текст")
    # Assert
    connection.login.assert_called_once_with("dekanat", "pw")
    names = [c[0] for c in connection.method_calls]
    assert names.index("starttls") < names.index("login") < names.index("send_message")


def test_smtp_mailer_without_username_does_not_log_in(smtp):
    # Arrange
    _, connection = smtp
    # Act
    SmtpMailer("smtp.vnu.example.edu").send("a@example.edu", SUBJECT, "текст")
    # Assert
    connection.login.assert_not_called()


def test_smtp_mailer_message_headers_and_body(smtp):
    # Arrange
    _, connection = smtp
    mailer = SmtpMailer("smtp.vnu.example.edu", sender="dekanat@vnu.example.edu")
    # Act
    mailer.send("a@example.edu", SUBJECT, "Ліквідуйте до 30.12.2026.")
    # Assert
    [message] = connection.send_message.call_args.args
    assert (message["From"], message["To"], message["Subject"]) == (
        "dekanat@vnu.example.edu",
        "a@example.edu",
        SUBJECT,
    )
    assert "30.12.2026" in message.get_content()


def test_default_port_is_587(smtp):
    smtp_class, _ = smtp
    SmtpMailer("smtp.vnu.example.edu").send("a@example.edu", SUBJECT, "текст")
    assert smtp_class.call_args == call("smtp.vnu.example.edu", 587, timeout=10)
