from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass, field

from psycopg import Connection, Error, connect

from orgtree.infrastructure.db.errors import DatabaseError


@dataclass(frozen=True)
class DatabaseConfig:
    """Параметры подключения к PostgreSQL."""

    host: str
    port: int
    dbname: str
    user: str
    password: str = field(repr=False)


@contextmanager
def open_connection(config: DatabaseConfig) -> Iterator[Connection]:
    """Открывает соединение с PostgreSQL по переданным параметрам.

    Таймаут установки соединения составляет 5 секунд.

    Raises:
        DatabaseError: если сервер недоступен, истек таймаут,
            отклонены учётные данные или соединение завершилось
            ошибкой драйвера.
    """

    try:
        connection = connect(
            host=config.host,
            port=config.port,
            dbname=config.dbname,
            user=config.user,
            password=config.password,
            connect_timeout=5,
        )
    except Error as error:
        raise DatabaseError("Не удалось подключиться к базе данных") from error

    try:
        with connection:
            yield connection
    except Error as error:
        raise DatabaseError(
            "Ошибка при работе с соединением базы данных"
        ) from error
