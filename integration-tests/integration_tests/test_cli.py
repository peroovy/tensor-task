import json
from pathlib import Path

import pytest
from integration_tests.helpers import run_cli, write_nodes

_OFFICE_TREE: list[dict[str, object]] = [
    {"id": 1, "ParentId": None, "Name": "Офис", "Type": 1},
    {"id": 2, "ParentId": 1, "Name": "Разработка", "Type": 2},
    {"id": 3, "ParentId": 2, "Name": "Иванов", "Type": 3},
    {"id": 4, "ParentId": 2, "Name": "Сидоров", "Type": 3},
    {"id": 5, "ParentId": 1, "Name": "Тестирование", "Type": 2},
    {"id": 6, "ParentId": 5, "Name": "Петров", "Type": 3},
]
_NESTED_TREE: list[dict[str, object]] = [
    {"id": 1, "ParentId": None, "Name": "Офис", "Type": 1},
    {"id": 2, "ParentId": 1, "Name": "Продажи", "Type": 2},
    {"id": 3, "ParentId": 2, "Name": "Корпоративные клиенты", "Type": 2},
    {"id": 4, "ParentId": 3, "Name": "Белова", "Type": 3},
    {"id": 5, "ParentId": 3, "Name": "Крылова", "Type": 3},
    {"id": 6, "ParentId": 1, "Name": "Поддержка", "Type": 2},
    {"id": 7, "ParentId": 6, "Name": "Морозов", "Type": 3},
]

_UNAVAILABLE_DB_ENV = {"PGHOST": "127.0.0.1", "PGPORT": "1"}
_UNAVAILABLE_DB_MESSAGE = "Не удалось подключиться к базе данных"


def test_import_from_stdin_and_find_office_employees() -> None:
    """Проверяет импорт иерархии через pipe и выборку
    сотрудников одного офиса.
    """

    imported = run_cli("import", stdin=json.dumps(_OFFICE_TREE))
    found = run_cli("find", "3")

    assert imported.returncode == 0
    assert imported.stdout.strip() == "Импортировано узлов: 6"
    assert found.returncode == 0
    assert sorted(found.stdout.strip().split(", ")) == [
        "Иванов",
        "Петров",
        "Сидоров",
    ]


def test_import_from_file_and_find_office_employees(tmp_path: Path) -> None:
    """Проверяет импорт иерархии из файла и выборку
    сотрудников одного офиса.
    """

    source = write_nodes(tmp_path / "office.json", _OFFICE_TREE)
    imported = run_cli("import", str(source))
    found = run_cli("find", "3")

    assert imported.returncode == 0
    assert imported.stdout.strip() == "Импортировано узлов: 6"
    assert found.returncode == 0
    assert sorted(found.stdout.strip().split(", ")) == [
        "Иванов",
        "Петров",
        "Сидоров",
    ]


def test_find_includes_employees_of_nested_departments(tmp_path: Path) -> None:
    """Проверяет, что find учитывает сотрудников вложенных отделов."""

    source = write_nodes(tmp_path / "nested.json", _NESTED_TREE)
    imported = run_cli("import", str(source))
    found = run_cli("find", "4")

    assert imported.returncode == 0
    assert found.returncode == 0
    assert sorted(found.stdout.strip().split(", ")) == [
        "Белова",
        "Крылова",
        "Морозов",
    ]


def test_import_accepts_children_before_parents(tmp_path: Path) -> None:
    """Проверяет импорт JSON, в котором потомки записаны раньше родителей."""

    source = write_nodes(
        tmp_path / "children_first.json",
        [
            {"id": 3, "ParentId": 2, "Name": "Иванов", "Type": 3},
            {"id": 2, "ParentId": 1, "Name": "Отдел", "Type": 2},
            {"id": 1, "ParentId": None, "Name": "Офис", "Type": 1},
        ],
    )

    imported = run_cli("import", str(source))
    found = run_cli("find", "3")

    assert imported.returncode == 0
    assert imported.stdout.strip() == "Импортировано узлов: 3"
    assert found.returncode == 0
    assert found.stdout.strip() == "Иванов"


def test_import_overwrites_previous_data(tmp_path: Path) -> None:
    """Проверяет, что повторный импорт полностью заменяет
    ранее загруженные узлы.
    """

    first_source = write_nodes(tmp_path / "office.json", _OFFICE_TREE)
    second_source = write_nodes(
        tmp_path / "office_only.json",
        [{"id": 1, "ParentId": None, "Name": "Офис", "Type": 1}],
    )

    first = run_cli("import", str(first_source))
    second = run_cli("import", str(second_source))
    found = run_cli("find", "3")

    assert first.returncode == 0
    assert second.returncode == 0
    assert second.stdout.strip() == "Импортировано узлов: 1"
    assert found.returncode == 1
    assert "Сотрудник id=3 не найден" in found.stderr


@pytest.mark.parametrize(
    ("employee_id", "message"),
    [
        ("999", "Сотрудник id=999 не найден"),
        ("1", "Узел id=1 является офисом, а не сотрудником"),
        ("2", "Узел id=2 является отделом, а не сотрудником"),
    ],
    ids=["missing-employee", "office", "department"],
)
def test_find_rejects_missing_or_non_employee(
    tmp_path: Path, employee_id: str, message: str
) -> None:
    """Проверяет отказ find для отсутствующего id, офиса и отдела."""

    source = write_nodes(tmp_path / "office.json", _OFFICE_TREE)
    imported = run_cli("import", str(source))
    found = run_cli("find", employee_id)

    assert imported.returncode == 0
    assert found.returncode == 1
    assert message in found.stderr


def test_import_missing_file_prints_error() -> None:
    """Проверяет сообщение CLI, если JSON-файл не найден."""

    imported = run_cli("import", "/tmp/orgtree-missing.json")

    assert imported.returncode == 1
    assert "Не найден файл /tmp/orgtree-missing.json" in imported.stderr


def test_import_invalid_json_from_stdin_prints_error() -> None:
    """Проверяет сообщение CLI при некорректном JSON из stdin."""

    imported = run_cli("import", stdin="{}")

    assert imported.returncode == 1
    assert "Некорректный формат файла" in imported.stderr


@pytest.mark.parametrize(
    ("payload", "message"),
    [
        ("{}", "Некорректный формат файла"),
        (
            json.dumps(
                [
                    {"id": 1, "ParentId": None, "Name": "Офис", "Type": 1},
                    {
                        "id": 1,
                        "ParentId": None,
                        "Name": "Другой офис",
                        "Type": 1,
                    },
                ]
            ),
            "Обнаружен дублирующийся узел id=1",
        ),
        (
            json.dumps(
                [{"id": 1, "ParentId": None, "Name": "Отдел", "Type": 2}]
            ),
            "Обнаружен корневой узел с неверным типом id=1 type=2",
        ),
        (
            json.dumps(
                [
                    {"id": 1, "ParentId": None, "Name": "Офис", "Type": 1},
                    {"id": 2, "ParentId": 99, "Name": "Отдел", "Type": 2},
                ]
            ),
            "Не найден родитель для узла id=2 parent_id=99",
        ),
        (
            json.dumps(
                [
                    {"id": 1, "ParentId": None, "Name": "Офис", "Type": 1},
                    {"id": 2, "ParentId": 1, "Name": "Иванов", "Type": 3},
                ]
            ),
            "Обнаружено нарушение порядка в графе "
            "parent_id=1 parent_type=1 child_id=2 child_type=3",
        ),
        (
            json.dumps(
                [
                    {"id": 1, "ParentId": None, "Name": "Офис", "Type": 1},
                    {"id": 2, "ParentId": 3, "Name": "Отдел A", "Type": 2},
                    {"id": 3, "ParentId": 2, "Name": "Отдел B", "Type": 2},
                ]
            ),
            "Обнаружен цикл в иерархии id=2",
        ),
    ],
    ids=[
        "invalid-json",
        "duplicate-id",
        "invalid-root",
        "missing-parent",
        "invalid-type-order",
        "cycle",
    ],
)
def test_import_rejects_invalid_payload(
    tmp_path: Path, payload: str, message: str
) -> None:
    """Проверяет текстовые сообщения CLI при ошибках импорта."""

    source = tmp_path / "invalid.json"
    source.write_text(payload, encoding="utf-8")

    imported = run_cli("import", str(source))

    assert imported.returncode == 1
    assert message in imported.stderr


def test_import_prints_error_when_database_unavailable(tmp_path: Path) -> None:
    """Проверяет сообщение CLI, если PostgreSQL недоступен при импорте."""

    source = write_nodes(tmp_path / "office.json", _OFFICE_TREE)
    imported = run_cli(
        "import", str(source), env=_UNAVAILABLE_DB_ENV, timeout=10
    )

    assert imported.returncode == 1
    assert _UNAVAILABLE_DB_MESSAGE in imported.stderr


def test_find_prints_error_when_database_unavailable() -> None:
    """Проверяет сообщение CLI, если PostgreSQL недоступен при поиске."""

    found = run_cli("find", "3", env=_UNAVAILABLE_DB_ENV, timeout=10)

    assert found.returncode == 1
    assert _UNAVAILABLE_DB_MESSAGE in found.stderr


def test_find_without_import_prints_error() -> None:
    """Проверяет сообщение CLI, если find вызван до первого импорта."""

    found = run_cli("find", "3")

    assert found.returncode == 1
    assert "Ошибка при работе с соединением базы данных" in found.stderr
