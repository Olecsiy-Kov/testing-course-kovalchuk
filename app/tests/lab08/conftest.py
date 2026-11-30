"""Фікстури E2E-тестів ЛР 8: сервер API з вебінтерфейсом і вхід для ролей."""

import itertools
import shutil
import socket
import threading
import time
from pathlib import Path

import pytest
import uvicorn

from student_portal.api import create_app
from student_portal.storage import load_group

from .pages.login_page import LoginPage
from .pages.student_card import StudentCard
from .pages.students_page import StudentsPage

DATA = Path(__file__).resolve().parents[2] / "data" / "group.json"
_counter = itertools.count(1)


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@pytest.fixture(scope="session")
def base_url(tmp_path_factory):
    """API і вебінтерфейс на копії data/group.json (перевага над pytest-playwright)."""
    data = tmp_path_factory.mktemp("data") / "group.json"
    shutil.copy(DATA, data)
    port = free_port()
    server = uvicorn.Server(
        uvicorn.Config(create_app(load_group(data)), port=port, log_level="warning")
    )
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    while not server.started:
        time.sleep(0.05)
    yield f"http://127.0.0.1:{port}"
    server.should_exit = True
    thread.join()


@pytest.fixture
def unique_email():
    return f"e2e{next(_counter)}-{time.time_ns()}@students.example.edu"


@pytest.fixture
def login(page, base_url):
    return LoginPage(page, base_url).open()


@pytest.fixture
def as_admin(login):
    login.login("admin-token")
    return StudentsPage(login.page).wait_loaded()


@pytest.fixture
def as_teacher(login):
    login.login("teacher-token")
    return StudentsPage(login.page).wait_loaded()


@pytest.fixture
def card(page):
    return StudentCard(page)


def known_defect(issue: str):
    return pytest.mark.xfail(strict=True, reason=f"відомий дефект {issue}")
