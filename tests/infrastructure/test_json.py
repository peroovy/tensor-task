import pytest
from pydantic import ValidationError

from orgtree.domain.node import Node, NodeType
from orgtree.infrastructure.json import read_nodes


@pytest.mark.parametrize(
    ("payload", "expected"),
    [
        ["[]", []],
        [
            '[{"id": 1, "ParentId": null, "Name": "O", "Type": 1}]',
            [Node(id=1, parent_id=None, name="O", type=NodeType.OFFICE)],
        ],
        [
            '[{"id": 1, "ParentId": null, "Name": "O", "Type": 2}]',
            [Node(id=1, parent_id=None, name="O", type=NodeType.DEPARTMENT)],
        ],
        [
            '[{"id": 1, "ParentId": null, "Name": "O", "Type": 3}]',
            [Node(id=1, parent_id=None, name="O", type=NodeType.EMPLOYEE)],
        ],
        [
            '[{"id": 1, "ParentId": 0, "Name": "O", "Type": 1}]',
            [Node(id=1, parent_id=0, name="O", type=NodeType.OFFICE)],
        ],
        [
            '[{"id": 1, "ParentId": null, "Name": "O", "Type": 1}, '
            '{"id": 2, "ParentId": 1, "Name": "D", "Type": 2}]',
            [
                Node(id=1, parent_id=None, name="O", type=NodeType.OFFICE),
                Node(id=2, parent_id=1, name="D", type=NodeType.DEPARTMENT),
            ],
        ],
    ],
)
def test_read_nodes(payload: str, expected: list[Node]) -> None:
    """Проверяет, что корректный JSON разбирается в ожидаемый список узлов."""

    actual = read_nodes(payload)

    assert sorted(actual, key=lambda x: x.id) == sorted(
        expected, key=lambda x: x.id
    )


@pytest.mark.parametrize(
    "payload",
    [
        "",
        "{}",
        '[{"id": 1, "parentId": null, "name": "O", "type": 1}]',
        '[{"id": 1, "parent_id": null, "Name": "O", "Type": 1}]',
        '[{"id": 1, "parent_id": , "Name": "O", "Type": 1}',
        '[{"id": -1, "ParentId": -1, "Name": "", "Type": 1}]',
        '[{"id": 1, "ParentId": null, "Name": "O", "Type": -1}]',
        '[{"id": 1, "ParentId": null, "Name": "O", "Type": 4}]',
    ],
)
def test_read_nodes_error(payload: str) -> None:
    """Проверяет, что некорректный JSON отклоняется с ValidationError."""

    with pytest.raises(ValidationError):
        read_nodes(payload)
