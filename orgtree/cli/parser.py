import getpass
import os
from argparse import ArgumentDefaultsHelpFormatter, ArgumentParser, Namespace, RawDescriptionHelpFormatter

from orgtree.cli.error_handlers import exit_error


class _HelpFormatter(ArgumentDefaultsHelpFormatter, RawDescriptionHelpFormatter):
    """Показывает значения по умолчанию и сохраняет переносы строк в описании."""


def parse_args() -> Namespace:
    """Собирает парсер CLI и разбирает аргументы командной строки."""

    parser = _create_parser()
    _add_connection_arguments(parser)
    _add_commands(parser)

    args = parser.parse_args()
    args.password = _read_password()

    return args


def _create_parser() -> ArgumentParser:
    """Создаёт корневой парсер с описанием программы и примерами запуска."""

    return ArgumentParser(
        prog="orgtree",
        description=(
            "Импортирует иерархию офисов, отделов и сотрудников из JSON в PostgreSQL "
            "и находит всех сотрудников офиса по идентификатору сотрудника."
        ),
        epilog=(
            "Примеры:\n"
            "  orgtree import contrib/tree.json\n"
            "  orgtree --port 5433 find 3\n"
            "  orgtree import - < contrib/tree.json\n"
            "\n"
            "Справка по команде:\n"
            "  orgtree import --help\n"
            "  orgtree find --help\n"
            "\n"
            "Пароль запрашивается скрытым вводом. Для запуска без терминала задайте PGPASSWORD."
        ),
        formatter_class=_HelpFormatter,
    )


def _add_connection_arguments(parser: ArgumentParser) -> None:
    """Добавляет параметры подключения к PostgreSQL.

    Значения по умолчанию берутся из PGHOST, PGPORT, PGUSER и PGDATABASE, если переменные заданы.
    Пароль читается отдельно: из PGPASSWORD или скрытым вводом.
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
        help="порт PostgreSQL, можно задать через PGPORT; для Compose с хоста обычно 5433",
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


def _read_password() -> str:
    """Возвращает пароль из PGPASSWORD или читает его скрытым вводом в терминале.

    Введённые символы не отображаются. Если терминал недоступен и PGPASSWORD не задан,
    команда завершается с ошибкой.
    """

    password = os.environ.get("PGPASSWORD")
    if password is not None:
        return password

    try:
        return getpass.getpass("Пароль PostgreSQL: ")
    except EOFError:
        exit_error("Не удалось прочитать пароль. Задайте PGPASSWORD или запустите команду в терминале")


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
            "Читает JSON-массив узлов и полностью заменяет содержимое таблицы nodes. "
            "Если source не указан или равен '-', данные читаются из stdin."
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
            "По идентификатору сотрудника находит его офис и печатает имена всех "
            "сотрудников этого офиса через запятую."
        ),
        epilog=("Пример:\n  orgtree --port 5433 find 3\nРезультат:\n  Иванов, Сидоров, Петров"),
        formatter_class=_HelpFormatter,
    )
    find_parser.add_argument(
        "employee_id",
        type=int,
        help="идентификатор сотрудника из импортированного JSON",
        metavar="employee_id",
    )
