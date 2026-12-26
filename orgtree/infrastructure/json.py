from pydantic import BaseModel, ConfigDict, Field, TypeAdapter

from orgtree.domain.node import Node, NodeType


class NodeSchema(BaseModel):
    """JSON-схема узла с полями id, ParentId, Name и Type."""

    id: int = Field(ge=0, alias="id")
    parent_id: int | None = Field(ge=0, alias="ParentId")
    name: str = Field(min_length=1, alias="Name")
    type: NodeType = Field(alias="Type")

    model_config = ConfigDict(
        strict=True,
        extra="forbid",
        str_strip_whitespace=True,
    )

    def to_model(self) -> Node:
        """Преобразует JSON-схему узла в доменную модель."""

        return Node(
            id=self.id,
            parent_id=self.parent_id,
            name=self.name,
            type=self.type,
        )


def read_nodes(payload: str) -> list[Node]:
    """Разбирает JSON-массив узлов и возвращает список доменных моделей.

    Ожидаются объекты с полями id, ParentId, Name и Type.
    Лишние поля, неверные типы и значения вне допустимого
    диапазона отклоняются.
    """

    nodes = TypeAdapter(list[NodeSchema]).validate_json(payload)

    return [node.to_model() for node in nodes]
