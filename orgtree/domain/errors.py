from orgtree.domain.node import NodeType


class HierarchyError(Exception):
    """Базовая ошибка проверки иерархии узлов."""


class DuplicateNodeError(HierarchyError):
    """Узел с таким идентификатором уже есть в иерархии."""

    def __init__(self, node_id: int) -> None:
        """Сохраняет идентификатор узла, который встретился
        в списке повторно.
        """
        super().__init__()

        self.node_id = node_id


class InvalidRootTypeError(HierarchyError):
    """Корневой узел не является офисом."""

    def __init__(self, node_id: int, node_type: NodeType) -> None:
        """Сохраняет идентификатор и тип корневого узла,
        который не является офисом.
        """
        super().__init__()

        self.node_id = node_id
        self.node_type = node_type


class ParentNodeNotFoundError(HierarchyError):
    """Родительский узел отсутствует в иерархии."""

    def __init__(self, child_id: int, parent_id: int) -> None:
        """Сохраняет идентификаторы дочернего узла
        и отсутствующего родителя.
        """
        super().__init__()

        self.child_id = child_id
        self.parent_id = parent_id


class InvalidHierarchyTypeOrderError(HierarchyError):
    """Тип потомка недопустим для типа родительского узла."""

    def __init__(
        self,
        child_id: int,
        child_type: NodeType,
        parent_id: int,
        parent_type: NodeType,
    ) -> None:
        """Сохраняет идентификаторы и типы узлов
        с недопустимой связью родитель-потомок.
        """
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
