import pytest

from orgtree.domain.errors import (
    DuplicateNodeError,
    HierarchyCycleError,
    InvalidHierarchyTypeOrderError,
    InvalidRootTypeError,
    ParentNodeNotFoundError,
)
from orgtree.domain.hierarchy import validate_hierarchy
from orgtree.domain.node import Node, NodeType


def test_accepts_office_department_employee_chain() -> None:
    """Проверяет корректную цепочку офис -> отдел -> сотрудник."""

    nodes = [
        Node(id=1, parent_id=None, name="Office", type=NodeType.OFFICE),
        Node(id=2, parent_id=1, name="Department", type=NodeType.DEPARTMENT),
        Node(id=3, parent_id=2, name="Employee", type=NodeType.EMPLOYEE),
    ]

    validate_hierarchy(nodes)


def test_accepts_department_under_department() -> None:
    """Проверяет, что отдел может быть потомком другого отдела."""

    nodes = [
        Node(id=1, parent_id=None, name="Office", type=NodeType.OFFICE),
        Node(
            id=2,
            parent_id=1,
            name="Parent department",
            type=NodeType.DEPARTMENT,
        ),
        Node(
            id=3,
            parent_id=2,
            name="Child department",
            type=NodeType.DEPARTMENT,
        ),
    ]

    validate_hierarchy(nodes)


def test_accepts_children_listed_before_their_parents() -> None:
    """Проверяет, что порядок узлов во входном списке
    не влияет на валидацию.
    """

    nodes = [
        Node(id=3, parent_id=2, name="Employee", type=NodeType.EMPLOYEE),
        Node(id=2, parent_id=1, name="Department", type=NodeType.DEPARTMENT),
        Node(id=1, parent_id=None, name="Office", type=NodeType.OFFICE),
    ]

    validate_hierarchy(nodes)


def test_accepts_siblings_with_a_shared_parent() -> None:
    """Проверяет, что у одного родителя может быть несколько потомков."""

    nodes = [
        Node(id=1, parent_id=None, name="Office", type=NodeType.OFFICE),
        Node(id=2, parent_id=1, name="Department", type=NodeType.DEPARTMENT),
        Node(id=3, parent_id=2, name="First employee", type=NodeType.EMPLOYEE),
        Node(
            id=4, parent_id=2, name="Second employee", type=NodeType.EMPLOYEE
        ),
    ]

    validate_hierarchy(nodes)


@pytest.mark.parametrize(
    "office_ids",
    [
        pytest.param((), id="empty-hierarchy"),
        pytest.param((1,), id="single-root-office"),
        pytest.param((1, 2), id="multiple-root-offices"),
    ],
)
def test_accepts_hierarchy_without_non_root_nodes(
    office_ids: tuple[int, ...],
) -> None:
    """Проверяет пустой иерархии, состоящие только из корневых офисов."""

    nodes = [
        Node(
            id=office_id,
            parent_id=None,
            name=f"Office {office_id}",
            type=NodeType.OFFICE,
        )
        for office_id in office_ids
    ]

    validate_hierarchy(nodes)


@pytest.mark.parametrize(
    "root_type",
    [
        pytest.param(NodeType.DEPARTMENT, id="department-as-root"),
        pytest.param(NodeType.EMPLOYEE, id="employee-as-root"),
    ],
)
def test_rejects_non_office_root(root_type: NodeType) -> None:
    """Проверяет отказ, если корневой узел не является офисом."""

    root = Node(id=3, parent_id=None, name="Invalid root", type=root_type)

    with pytest.raises(InvalidRootTypeError) as exc_info:
        validate_hierarchy([root])

    assert exc_info.value.node_id == 3
    assert exc_info.value.node_type == root_type


def test_rejects_reference_to_missing_parent() -> None:
    """Проверяет отказ, если parent_id ссылается на отсутствующий узел."""

    nodes = [
        Node(id=1, parent_id=None, name="Office", type=NodeType.OFFICE),
        Node(id=2, parent_id=99, name="Department", type=NodeType.DEPARTMENT),
    ]

    with pytest.raises(ParentNodeNotFoundError) as exc_info:
        validate_hierarchy(nodes)

    assert exc_info.value.child_id == 2
    assert exc_info.value.parent_id == 99


def test_rejects_duplicate_node_id() -> None:
    """Проверяет отказ при повторяющемся идентификаторе узла."""

    nodes = [
        Node(id=1, parent_id=None, name="First office", type=NodeType.OFFICE),
        Node(id=1, parent_id=None, name="Second office", type=NodeType.OFFICE),
    ]

    with pytest.raises(DuplicateNodeError) as exc_info:
        validate_hierarchy(nodes)

    assert exc_info.value.node_id == 1


@pytest.mark.parametrize(
    ("parent_id", "child_type"),
    [
        pytest.param(1, NodeType.OFFICE, id="office-under-office"),
        pytest.param(1, NodeType.EMPLOYEE, id="employee-under-office"),
        pytest.param(2, NodeType.OFFICE, id="office-under-department"),
        pytest.param(3, NodeType.OFFICE, id="office-under-employee"),
        pytest.param(3, NodeType.DEPARTMENT, id="department-under-employee"),
        pytest.param(3, NodeType.EMPLOYEE, id="employee-under-employee"),
    ],
)
def test_rejects_invalid_parent_child_type_pair(
    parent_id: int,
    child_type: NodeType,
) -> None:
    """Проверяет отказ при недопустимой паре типов родителя и потомка."""

    valid_chain = {
        1: Node(id=1, parent_id=None, name="Office", type=NodeType.OFFICE),
        2: Node(
            id=2, parent_id=1, name="Department", type=NodeType.DEPARTMENT
        ),
        3: Node(id=3, parent_id=2, name="Employee", type=NodeType.EMPLOYEE),
    }
    child = Node(
        id=4, parent_id=parent_id, name="Invalid child", type=child_type
    )

    with pytest.raises(InvalidHierarchyTypeOrderError) as exc_info:
        validate_hierarchy([*valid_chain.values(), child])

    assert exc_info.value.child_id == child.id
    assert exc_info.value.child_type == child_type
    assert exc_info.value.parent_id == parent_id
    assert exc_info.value.parent_type == valid_chain[parent_id].type


@pytest.mark.parametrize(
    ("parent_links", "cycle_ids"),
    [
        pytest.param(((2, 2),), (2,), id="department-is-its-own-parent"),
        pytest.param(
            ((2, 3), (3, 2)), (2, 3), id="two-departments-form-a-cycle"
        ),
        pytest.param(
            ((4, 2), (2, 3), (3, 2)),
            (2, 3),
            id="department-parent-chain-enters-a-cycle",
        ),
    ],
)
def test_rejects_department_cycle_even_with_valid_root_office(
    parent_links: tuple[tuple[int, int], ...],
    cycle_ids: tuple[int, ...],
) -> None:
    """Проверяет отказ при цикле отделов даже при наличии
    корректного корневого офиса.
    """

    office = Node(id=1, parent_id=None, name="Office", type=NodeType.OFFICE)
    departments = [
        Node(
            id=node_id,
            parent_id=parent_id,
            name=f"Department {node_id}",
            type=NodeType.DEPARTMENT,
        )
        for node_id, parent_id in parent_links
    ]

    with pytest.raises(HierarchyCycleError) as exc_info:
        validate_hierarchy([office, *departments])

    assert exc_info.value.node_id in cycle_ids
