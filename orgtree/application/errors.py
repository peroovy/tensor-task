from orgtree.domain.node import NodeType


class EmployeeNotFoundError(Exception):
    """Сотрудник с указанным идентификатором отсутствует."""

    def __init__(self, employee_id: int) -> None:
        """Сохраняет идентификатор отсутствующего сотрудника."""
        super().__init__()

        self.employee_id = employee_id


class NodeIsNotEmployeeError(Exception):
    """Узел существует, но не является сотрудником."""

    def __init__(self, node_id: int, node_type: NodeType) -> None:
        """Сохраняет идентификатор и тип узла,
        который не является сотрудником.
        """
        super().__init__()

        self.node_id = node_id
        self.node_type = node_type
