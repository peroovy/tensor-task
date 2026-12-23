from orgtree.domain.node import Node, NodeType


class HierarchyError(Exception):
    """Базовая ошибка проверки иерархии узлов."""


class DuplicateNodeError(HierarchyError):
    """Узел с таким идентификатором уже есть в иерархии."""

    def __init__(self, node_id: int) -> None:
        """Сохраняет идентификатор узла, который встретился в списке повторно."""
        super().__init__()

        self.node_id = node_id


class InvalidRootTypeError(HierarchyError):
    """Корневой узел не является офисом."""

    def __init__(self, node_id: int, node_type: "NodeType") -> None:
        """Сохраняет идентификатор и тип корневого узла, который не является офисом."""
        super().__init__()

        self.node_id = node_id
        self.node_type = node_type


class ParentNodeNotFoundError(HierarchyError):
    """Родительский узел отсутствует в иерархии."""

    def __init__(self, child_id: int, parent_id: int) -> None:
        """Сохраняет идентификаторы дочернего узла и отсутствующего родителя."""
        super().__init__()

        self.child_id = child_id
        self.parent_id = parent_id


class InvalidHierarchyTypeOrderError(HierarchyError):
    """Тип потомка недопустим для типа родительского узла."""

    def __init__(
        self,
        child_id: int,
        child_type: "NodeType",
        parent_id: int,
        parent_type: "NodeType",
    ) -> None:
        """Сохраняет идентификаторы и типы узлов с недопустимой связью родитель-потомок."""
        super().__init__()

        self.child_id = child_id
        self.child_type = child_type
        self.parent_id = parent_id
        self.parent_type = parent_type


class HierarchyCycleError(HierarchyError):
    """В цепочке parent_id обнаружен цикл."""

    def __init__(self, node_id: int) -> None:
        """Сохраняет идентификатор узла, на котором обнаружен цикл."""
        super().__init__()

        self.node_id = node_id


def validate_hierarchy(nodes: list[Node]) -> None:
    """Проверяет, что список узлов образует корректный лес офисов, отделов и сотрудников.

    Допускаются несколько корневых офисов, вложенные отделы и произвольный порядок узлов.
    Пустой список считается корректным.

    Raises:
        DuplicateNodeError: если среди узлов есть повторяющийся идентификатор.
        InvalidRootTypeError: если корневой узел не является офисом.
        ParentNodeNotFoundError: если parent_id ссылается на отсутствующий узел.
        InvalidHierarchyTypeOrderError: если тип потомка недопустим для типа родителя.
        HierarchyCycleError: если в цепочке parent_id обнаружен цикл.
    """

    nodes_by_id = _index_nodes_by_id(nodes)

    _validate_roots_are_offices(nodes)
    _validate_parents_exist(nodes, nodes_by_id)
    _validate_parent_child_types(nodes, nodes_by_id)
    _validate_parent_chain_has_no_cycles(nodes_by_id)


def _validate_roots_are_offices(nodes: list[Node]) -> None:
    """Проверяет, что каждый узел без родителя является офисом.

    Raises:
        InvalidRootTypeError: если корневой узел не является офисом.
    """

    for node in nodes:
        if node.parent_id is None and not node.is_office:
            raise InvalidRootTypeError(node_id=node.id, node_type=node.type)


def _validate_parents_exist(nodes: list[Node], nodes_by_id: dict[int, Node]) -> None:
    """Проверяет, что parent_id каждого некорневого узла указывает на существующий узел.

    Raises:
        ParentNodeNotFoundError: если parent_id ссылается на отсутствующий узел.
    """

    for child in nodes:
        if child.parent_id is None:
            continue

        if child.parent_id not in nodes_by_id:
            raise ParentNodeNotFoundError(
                child_id=child.id,
                parent_id=child.parent_id,
            )


def _validate_parent_child_types(nodes: list[Node], nodes_by_id: dict[int, Node]) -> None:
    """Проверяет допустимый порядок типов между родителем и потомком.

    Отдел может быть потомком офиса или другого отдела. Сотрудник может быть потомком только отдела.
    Офис не может иметь родителя.
    Перед вызовом родители уже должны существовать в nodes_by_id.

    Raises:
        InvalidHierarchyTypeOrderError: если тип потомка недопустим для типа родителя.
    """

    for child in nodes:
        if child.parent_id is None:
            continue

        parent = nodes_by_id[child.parent_id]

        if not (child.type - parent.type == 1 or child.type == parent.type == NodeType.DEPARTMENT):
            raise InvalidHierarchyTypeOrderError(
                child_id=child.id,
                child_type=child.type,
                parent_id=parent.id,
                parent_type=parent.type,
            )


def _validate_parent_chain_has_no_cycles(nodes_by_id: dict[int, Node]) -> None:
    """Проверяет отсутствие циклов при подъёме по цепочкам parent_id.

    Raises:
        HierarchyCycleError: если при обходе предков узел встречается повторно.
    """

    checked: set[int] = set()

    for start_id in nodes_by_id:
        path: set[int] = set()
        current_id: int | None = start_id

        while current_id is not None and current_id not in checked:
            if current_id in path:
                raise HierarchyCycleError(node_id=current_id)

            path.add(current_id)
            current_id = nodes_by_id[current_id].parent_id

        checked.update(path)


def _index_nodes_by_id(nodes: list[Node]) -> dict[int, Node]:
    """Строит словарь узлов по идентификатору.

    Raises:
        DuplicateNodeError: если среди узлов есть повторяющийся идентификатор.
    """

    nodes_by_id: dict[int, Node] = {}

    for node in nodes:
        if node.id in nodes_by_id:
            raise DuplicateNodeError(node_id=node.id)

        nodes_by_id[node.id] = node

    return nodes_by_id
