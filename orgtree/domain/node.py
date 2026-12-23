from dataclasses import dataclass
from enum import IntEnum, unique


@unique
class NodeType(IntEnum):
    """Тип узла иерархии: офис, отдел или сотрудник."""

    OFFICE = 1
    DEPARTMENT = 2
    EMPLOYEE = 3


@dataclass(frozen=True)
class Node:
    """Узел иерархии организации."""

    id: int
    parent_id: int | None
    name: str
    type: NodeType

    @property
    def is_office(self) -> bool:
        """Возвращает True, если узел является офисом."""

        return self.type == NodeType.OFFICE
