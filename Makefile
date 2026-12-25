ORGTREE_SRC := orgtree
SOURCES := $(ORGTREE_SRC) tests integration-tests

VENV_DIR := .venv
BIN_DIR := $(VENV_DIR)/bin

.PHONY: install uninstall venv dep dev-dep lint mypy format test test-unit test-integration postgres stop-postgres

install:
	pipx install .

uninstall:
	pipx uninstall $(ORGTREE_SRC)

venv:
	python3 -m venv $(VENV_DIR)
	$(BIN_DIR)/pip install --upgrade pip

dep:
	$(BIN_DIR)/pip install -e .

dev-dep:
	$(BIN_DIR)/pip install -e ".[dev]"

lint:
	@echo "Linting pylint" && $(BIN_DIR)/pylint $(SOURCES)
	@echo "Linting black" && $(BIN_DIR)/black --check $(SOURCES)

mypy:
	$(BIN_DIR)/mypy $(SOURCES)

format:
	@echo "Formatting isort" && $(BIN_DIR)/isort $(SOURCES)
	@echo "Formatting black" && $(BIN_DIR)/black $(SOURCES)
	@echo "Formatting autoflake" && $(BIN_DIR)/autoflake $(SOURCES)

test: test-unit test-integration

test-unit:
	$(BIN_DIR)/pytest -vv -s tests

test-integration:
	@set -eu; \
	compose="docker compose -f docker-compose.integration-test.yaml"; \
	trap "$$compose down -v" EXIT; \
	$$compose build; \
	$$compose up --wait -d postgres; \
	$$compose run --rm --no-deps tests

postgres:
	docker run --rm -d \
		--name orgtree-postgres \
		-e POSTGRES_USER=postgres \
		-e POSTGRES_PASSWORD=postgres \
		-e POSTGRES_DB=postgres \
		-p 5432:5432 \
	postgres:10.23-alpine3.16

stop-postgres:
	docker stop orgtree-postgres
