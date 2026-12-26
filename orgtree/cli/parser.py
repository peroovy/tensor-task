import os
from argparse import (
    ArgumentDefaultsHelpFormatter,
    ArgumentParser,
    Namespace,
    RawDescriptionHelpFormatter,
)


class _HelpFormatter(
    ArgumentDefaultsHelpFormatter, RawDescriptionHelpFormatter
):
    """Показывает значения по умолчанию
    и сохраняет переносы строк в описании.
    """


def parse_args() -> Namespace:
    """Собирает парсер CLI и разбирает аргументы командной строки."""

    parser = _create_parser()
    _add_connection_arguments(parser)
    _add_commands(parser)

    return parser.parse_args()


def _create_parser() -> ArgumentParser:
    """Создаёт корневой парсер с описанием программы и примерами запуска."""

    return ArgumentParser(
        prog="orgtree",
        description=(
            "Импортирует иерархию офисов, отделов и сотрудников "
            "из JSON в PostgreSQL и находит всех сотрудников офиса "
            "по идентификатору сотрудника."
        ),
        epilog=(
            "Примеры:\n"
            "  orgtree import contrib/tree.json\n"
            "  orgtree --port 5433 find 3\n"
            "  orgtree import < contrib/tree.json\n"
            "\n"
            "Справка по команде:\n"
            "  orgtree import --help\n"
            "  orgtree find --help\n"
            "\n"
        ),
        formatter_class=_HelpFormatter,
    )


def _add_connection_arguments(parser: ArgumentParser) -> None:
    """Добавляет параметры подключения к PostgreSQL.

    Значения по умолчанию берутся из PGHOST, PGPORT, PGUSER и PGDATABASE,
    если переменные заданы. Явный флаг командной строки имеет приоритет.
    """

    connection = parser.add_argument_group("подключение к PostgreSQL")
    connection.add_argument(
        "--host",
        type=str,
        default=os.environ.get("PGHOST", "127.0.0.1"),
        help="хост PostgreSQL, можно задать через PGHOST",
        metavar="HOST",
    )
    connection.add_argument(
        "--port",
        type=int,
        default=int(os.environ.get("PGPORT", "5432")),
        help="порт PostgreSQL, можно задать через PGPORT",
        metavar="PORT",
    )
    connection.add_argument(
        "--user",
        type=str,
        default=os.environ.get("PGUSER", "postgres"),
        help="пользователь PostgreSQL, можно задать через PGUSER",
        metavar="USER",
    )
    connection.add_argument(
        "--db",
        type=str,
        default=os.environ.get("PGDATABASE", "postgres"),
        help="имя базы данных, можно задать через PGDATABASE",
        metavar="DB",
    )


def _add_commands(parser: ArgumentParser) -> None:
    """Добавляет подкоманды."""

    commands = parser.add_subparsers(
        required=True,
        dest="command",
        title="команды",
        metavar="команда",
    )

    import_parser = commands.add_parser(
        "import",
        help="загрузить иерархию из JSON в базу данных",
        description=(
            "Читает JSON-массив узлов и полностью заменяет "
            "содержимое таблицы nodes. "
            "Если source не указан или равен '-', данные читаются "
            "из stdin."
        ),
        epilog=(
            "Примеры:\n"
            "  orgtree import contrib/tree.json\n"
            "  orgtree --port 5433 import contrib/tree.json\n"
            "  orgtree import < contrib/tree.json"
        ),
        formatter_class=_HelpFormatter,
    )
    import_parser.add_argument(
        "source",
        nargs="?",
        default="-",
        help="путь к JSON-файлу или '-' для чтения из stdin",
        metavar="source",
    )

    find_parser = commands.add_parser(
        "find",
        help="вывести сотрудников офиса по идентификатору сотрудника",
        description=(
            "По идентификатору сотрудника находит его офис "
            "и печатает имена всех сотрудников этого офиса "
            "через запятую."
        ),
        epilog=(
            "Пример:\n"
            "  orgtree --port 5433 find 3\n"
            "Результат:\n"
            "  Иванов, Сидоров, Петров"
        ),
        formatter_class=_HelpFormatter,
    )
    find_parser.add_argument(
        "employee_id",
        type=int,
        help="идентификатор сотрудника из импортированного JSON",
        metavar="employee_id",
    )
