from orgtree.application.errors import (
    EmployeeNotFoundError,
    NodeIsNotEmployeeError,
)
from orgtree.domain.hierarchy import validate_hierarchy
from orgtree.domain.node import NodeType
from orgtree.infrastructure.db.connection import (
    DatabaseConfig,
    open_connection,
)
from orgtree.infrastructure.db.queries import (
    find_node,
    find_office_colleagues,
    replace_nodes,
)
from orgtree.infrastructure.db.schema import apply_migrations
from orgtree.infrastructure.json import read_nodes


def import_nodes_from_json(database: DatabaseConfig, payload: str) -> int:
    """Импортирует иерархию узлов из JSON-строки в БД.

    Разбирает JSON, проверяет иерархию, применяет миграции схемы и полностью
    заменяет содержимое таблицы узлов. Возвращает число импортированных узлов.

    Raises:
        DuplicateNodeError: если среди узлов есть повторяющийся идентификатор.
        InvalidRootTypeError: если корневой узел не является офисом.
        ParentNodeNotFoundError: если parent_id ссылается
            на отсутствующий узел.
        InvalidHierarchyTypeOrderError: если тип потомка недопустим
            для типа родителя.
        HierarchyCycleError: если в цепочке parent_id обнаружен цикл.
        DatabaseError: если подключиться к базе данных
            или записать узлы не удалось.
    """

    nodes = read_nodes(payload)
    validate_hierarchy(nodes)

    with open_connection(database) as connection:
        apply_migrations(connection)
        replace_nodes(connection, nodes)

    return len(nodes)


def find_office_colleague_names(
    database: DatabaseConfig, employee_id: int
) -> list[str]:
    """Возвращает имена всех сотрудников офиса по идентификатору сотрудника.

    Raises:
        EmployeeNotFoundError: если узла с employee_id нет в базе.
        NodeIsNotEmployeeError: если узел существует,
            но является офисом или отделом.
        DatabaseError: если подключиться к базе данных
            или выполнить выборку не удалось.
    """

    with open_connection(database) as connection:
        node = find_node(connection, employee_id)

        if node is None:
            raise EmployeeNotFoundError(employee_id)

        if node.type != NodeType.EMPLOYEE:
            raise NodeIsNotEmployeeError(node_id=node.id, node_type=node.type)

        return find_office_colleagues(connection, employee_id)
