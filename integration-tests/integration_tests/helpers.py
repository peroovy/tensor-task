import json
import os
import subprocess
import sys
from pathlib import Path

from psycopg import connect


def reset_database() -> None:
    """Удаляет таблицы приложения, чтобы тесты не зависели
    от данных предыдущего запуска.
    """

    with connect(
        host=os.environ["PGHOST"],
        port=int(os.environ["PGPORT"]),
        dbname=os.environ["PGDATABASE"],
        user=os.environ["PGUSER"],
        password=os.environ["PGPASSWORD"],
        connect_timeout=5,
    ) as connection:
        with connection.transaction(), connection.cursor() as cursor:
            cursor.execute("DROP TABLE IF EXISTS nodes CASCADE")
            cursor.execute("DROP TABLE IF EXISTS schema_version")


def write_nodes(path: Path, nodes: list[dict[str, object]]) -> Path:
    """Записывает JSON-массив узлов во временный файл
    и возвращает путь к нему.
    """

    path.write_text(json.dumps(nodes), encoding="utf-8")
    return path


def run_cli(
    *args: str,
    stdin: str | None = None,
    timeout: float | None = None,
    env: dict[str, str] | None = None,
) -> subprocess.CompletedProcess[str]:
    """Запускает python -m orgtree. Подключение к БД берётся
    из переменных окружения.

    Если передан stdin, данные отправляются процессу как pipe.
    Значения env перекрывают переменные окружения текущего процесса.
    """

    process_env = os.environ.copy()
    if env is not None:
        process_env.update(env)

    return subprocess.run(
        [sys.executable, "-m", "orgtree", *args],
        env=process_env,
        input=stdin,
        capture_output=True,
        text=True,
        check=False,
        timeout=timeout,
    )
