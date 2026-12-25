from psycopg import Connection

from orgtree.domain.node import Node, NodeType

_NODES_TABLE = "nodes"


def replace_nodes(connection: Connection, nodes: list[Node]) -> None:
    """Полностью заменяет содержимое таблицы узлов переданным списком.

    Сначала очищает таблицу, затем вставляет все узлы в одной транзакции.
    """

    query = f"""
        INSERT INTO {_NODES_TABLE} (id, parent_id, name, type)
        VALUES (%s, %s, %s, %s)
    """
    params = ((node.id, node.parent_id, node.name, node.type.value) for node in nodes)

    with connection.transaction(), connection.cursor() as cursor:
        cursor.execute(f"TRUNCATE TABLE {_NODES_TABLE}")

        with cursor.copy(f"COPY {_NODES_TABLE} (id, parent_id, name, type) FROM STDIN") as copy:
            for node in nodes:
                copy.write_row((node.id, node.parent_id, node.name, node.type.value))

        cursor.execute(f"ANALYZE {_NODES_TABLE}")


def find_node(connection: Connection, node_id: int) -> Node | None:
    """Возвращает узел по идентификатору или None, если узла нет."""

    query = f"""
        SELECT id, parent_id, name, type
        FROM {_NODES_TABLE}
        WHERE id = %(id)s
    """

    with connection.cursor() as cursor:
        cursor.execute(query, {"id": node_id})
        row = cursor.fetchone()

    return Node(id=row[0], parent_id=row[1], name=row[2], type=NodeType(row[3])) if row else None


def find_office_colleagues(connection: Connection, employee_id: int) -> list[Node]:
    """Возвращает всех сотрудников офиса, которому принадлежит указанный сотрудник.

    Если узел с employee_id отсутствует или не является сотрудником, возвращает пустой список.
    Сотрудники отсортированы по id.
    """

    query = f"""
        WITH RECURSIVE ancestors AS (
            SELECT id, parent_id
            FROM {_NODES_TABLE}
            WHERE id = %(id)s AND type = %(employee)s

            UNION

            SELECT n.id, n.parent_id
            FROM ancestors a
            JOIN {_NODES_TABLE} n ON n.id = a.parent_id
        ),
        subtree AS (
            SELECT n.id, n.parent_id, n.name, n.type
            FROM ancestors a
            JOIN {_NODES_TABLE} n ON n.id = a.id
            WHERE a.parent_id IS NULL

            UNION

            SELECT n.id, n.parent_id, n.name, n.type
            FROM subtree s
            JOIN {_NODES_TABLE} n ON n.parent_id = s.id
            WHERE s.type <> %(employee)s
        )
        SELECT id, parent_id, name, type
        FROM subtree
        WHERE type = %(employee)s
        ORDER BY id
    """
    params = {
        "id": employee_id,
        "employee": NodeType.EMPLOYEE.value,
    }

    with connection.cursor() as cursor:
        cursor.execute(query, params)
        return [Node(id=row[0], parent_id=row[1], name=row[2], type=NodeType(row[3])) for row in cursor.fetchall()]
