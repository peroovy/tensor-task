import sys
from argparse import Namespace
from pathlib import Path
from typing import Callable

from pydantic import ValidationError

from orgtree.application.errors import (
    EmployeeNotFoundError,
    NodeIsNotEmployeeError,
)
from orgtree.application.services import (
    find_office_colleague_names,
    import_nodes_from_json,
)
from orgtree.cli.config import create_database_config
from orgtree.cli.error_handlers import exit_error, exit_validation_error
from orgtree.cli.formatters import node_type_name
from orgtree.domain.errors import (
    DuplicateNodeError,
    HierarchyCycleError,
    InvalidHierarchyTypeOrderError,
    InvalidRootTypeError,
    ParentNodeNotFoundError,
)
from orgtree.infrastructure.db.errors import DatabaseError


def create_command_handler(command: str) -> Callable[[Namespace], None]:
    """Возвращает обработчик CLI-команды."""

    return {
        "import": _import_command,
        "find": _find_command,
    }[command]


def _import_command(args: Namespace) -> None:
    """Читает JSON из файла или stdin и импортирует узлы в БД.

    Ошибки чтения файла, разбора JSON, проверки иерархии и БД
    печатаются в stderr.
    """

    try:
        if args.source == "-":
            if sys.stdin.isatty():
                exit_error(
                    "Не указан файл и не переданы данные в stdin. "
                    "См. orgtree import --help"
                )

            payload = sys.stdin.read()
        else:
            payload = Path(args.source).read_text("utf-8")

        imported_count = import_nodes_from_json(
            database=create_database_config(args),
            payload=payload,
        )

    except FileNotFoundError as error:
        exit_error(f"Не найден файл {error.filename}")

    except PermissionError as error:
        exit_error(f"Нет доступа к файлу {error.filename}")

    except ValidationError as error:
        exit_validation_error(error, title="Некорректный формат файла")

    except DuplicateNodeError as error:
        exit_error(f"Обнаружен дублирующийся узел id={error.node_id}")

    except InvalidRootTypeError as error:
        exit_error(
            "Обнаружен корневой узел с неверным типом "
            f"id={error.node_id} type={int(error.node_type)}"
        )

    except ParentNodeNotFoundError as error:
        exit_error(
            "Не найден родитель для узла "
            f"id={error.child_id} parent_id={error.parent_id}"
        )

    except InvalidHierarchyTypeOrderError as error:
        exit_error(
            "Обнаружено нарушение порядка в графе "
            f"parent_id={error.parent_id} "
            f"parent_type={int(error.parent_type)} "
            f"child_id={error.child_id} child_type={int(error.child_type)}"
        )

    except HierarchyCycleError as error:
        exit_error(f"Обнаружен цикл в иерархии id={error.node_id}")

    except DatabaseError as error:
        exit_error(str(error))

    print(f"Импортировано узлов: {imported_count}")


def _find_command(args: Namespace) -> None:
    """Печатает имена сотрудников офиса для указанного
    идентификатора сотрудника.

    Ошибки печатаются в stderr.
    """

    try:
        names = find_office_colleague_names(
            database=create_database_config(args),
            employee_id=args.employee_id,
        )
    except EmployeeNotFoundError as error:
        exit_error(f"Сотрудник id={error.employee_id} не найден")

    except NodeIsNotEmployeeError as error:
        exit_error(
            f"Узел id={error.node_id} является "
            f"{node_type_name(error.node_type)}, а не сотрудником"
        )

    except DatabaseError as error:
        exit_error(str(error))

    print(", ".join(names))
