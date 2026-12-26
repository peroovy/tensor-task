from pathlib import Path

from psycopg import Connection, Cursor

_VERSIONS_DIR = Path(__file__).resolve().parent / "versions"


def apply_migrations(connection: Connection) -> None:
    """Применяет ещё не выполненные SQL-миграции из каталога versions.

    Создаёт таблицу schema_version, если её нет, читает текущую версию схемы
    и по очереди выполняет файлы с большим номером. Каждая миграция фиксируется
    отдельно: ошибка текущей миграции не отменяет уже применённые.
    """

    with connection.transaction(), connection.cursor() as cursor:
        _create_schema_version_table(cursor)
        current_version = _get_current_version(cursor)

    migrations = load_migration_files(_VERSIONS_DIR)
    pending_migrations = [
        (version_num, file_path)
        for version_num, file_path in migrations
        if version_num > current_version
    ]

    for version_num, file_path in pending_migrations:
        execute_migration(connection, version_num, file_path)


def _create_schema_version_table(cursor: Cursor) -> None:
    """Создаёт таблицу schema_version и записывает нулевую версию,
    если строки ещё нет.
    """

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS schema_version (
            id SMALLINT PRIMARY KEY CHECK (id = 1),
            version_num INTEGER NOT NULL
        )
        """)
    cursor.execute("""
        INSERT INTO schema_version (id, version_num)
        VALUES (1, 0)
        ON CONFLICT (id) DO NOTHING
        """)


def _get_current_version(cursor: Cursor) -> int:
    """Возвращает текущий номер версии схемы.

    Если строки в schema_version нет, считает версию равной нулю.
    """

    cursor.execute("SELECT version_num FROM schema_version WHERE id = 1")

    row = cursor.fetchone()

    return int(row[0]) if row else 0


def load_migration_files(migrations_dir: Path) -> list[tuple[int, Path]]:
    """Возвращает SQL-миграции из каталога, отсортированные по номеру версии.

    Номер версии берётся из префикса имени файла до первого подчёркивания:
    ``0001_create_nodes.sql`` даёт версию 1.

    Raises:
        ValueError: если имя файла не начинается с целого номера версии,
            номер версии повторяется или файл миграции пустой.
    """

    migrations: list[tuple[int, Path]] = []
    versions: dict[int, Path] = {}

    for path in migrations_dir.glob("*.sql"):
        version_num = int(path.name.split("_", maxsplit=1)[0])

        if version_num in versions:
            raise ValueError(
                f"Повторяется номер миграции {version_num}: "
                f"{versions[version_num].name}, {path.name}"
            )

        if not path.read_bytes().strip():
            raise ValueError(f"Пустой файл миграции {path.name}")

        versions[version_num] = path
        migrations.append((version_num, path))

    migrations.sort(key=lambda item: item[0])

    return migrations


def execute_migration(
    connection: Connection, version_num: int, file_path: Path
) -> None:
    """Выполняет одну SQL-миграцию в отдельной транзакции
    и записывает её номер.

    Если SQL завершится ошибкой, откатывается только эта миграция.

    Raises:
        ValueError: если файл миграции пустой.
    """

    sql = file_path.read_bytes().strip()

    if not sql:
        raise ValueError(f"Пустой файл миграции {file_path.name}")

    with connection.transaction(), connection.cursor() as cursor:
        cursor.execute(sql)
        cursor.execute(
            "UPDATE schema_version SET version_num = %s WHERE id = 1",
            (version_num,),
        )
