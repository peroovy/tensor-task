from collections.abc import Iterator

import pytest
from integration_tests.helpers import reset_database


@pytest.fixture(autouse=True)
def clean_database() -> Iterator[None]:
    """Очищает PostgreSQL до и после каждого интеграционного теста."""

    yield

    reset_database()
