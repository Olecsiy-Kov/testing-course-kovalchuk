"""Спільні фікстури інтеграційних тестів Р-22 (PostgreSQL у контейнері)."""

import psycopg
import pytest

from student_portal.repository import StudentRepository

POSTGRES_IMAGE = "postgres:18-alpine"  # версію зафіксовано, не latest


@pytest.fixture(scope="session")
def database_url():
    """Один контейнер на весь запуск: старт PostgreSQL триває секунди."""
    docker = pytest.importorskip("docker")
    from testcontainers.community.postgres import PostgresContainer

    try:
        container = PostgresContainer(POSTGRES_IMAGE, driver=None).start()
    except docker.errors.DockerException as error:
        pytest.skip(f"Docker недоступний: {error}")
    yield container.get_connection_url()
    container.stop()


@pytest.fixture
def connection(database_url):
    """Одна транзакція на тест, яку відкочують навіть після успішного тесту."""
    with (
        psycopg.connect(database_url) as connection,
        connection.transaction(force_rollback=True),
    ):
        yield connection


@pytest.fixture
def repository(connection):
    repository = StudentRepository(connection)
    repository.create_schema()
    return repository
