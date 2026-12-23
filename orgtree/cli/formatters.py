from orgtree.domain.node import NodeType


def node_type_name(node_type: NodeType) -> str:
    """Возвращает название типа узла для сообщения об ошибке."""

    if node_type == NodeType.OFFICE:
        return "офисом"

    if node_type == NodeType.DEPARTMENT:
        return "отделом"

    return "сотрудником"
