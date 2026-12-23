# syntax=docker/dockerfile:1

FROM python:3.11.18-alpine3.25

ENV PYTEST_VERSION=9.2.0

RUN --mount=type=tmpfs,target=/tmp/build \
    --mount=type=bind,source=pyproject.toml,target=/tmp/build/pyproject.toml,readonly \
    --mount=type=bind,source=orgtree,target=/tmp/build/orgtree,readonly \
    pip install --no-cache-dir /tmp/build pytest==$PYTEST_VERSION

ENV TESTS_DIR=/integration_tests
ENV PYTHONUNBUFFERED=1

COPY integration-tests/integration_tests $TESTS_DIR

WORKDIR $TESTS_DIR

CMD ["pytest", "-vv", "-s", "."]
