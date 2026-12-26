# Разработка

[← К оглавлению](../README.md)

Перед локальными проверками установите зависимости: [Установка](installation.md#зависимости-для-разработки).

Проверяются каталоги `orgtree`, `tests` и `integration-tests`. Настройки инструментов заданы в `pyproject.toml`.

## Линтеры и типы

| Инструмент | Версия | Зачем нужен |
| --- | --- | --- |
| `pylint` | `4.2.1` | Статический анализ кода |
| `mypy` | `2.5.0` | Проверка типов |
| `black` | `26.12.0` | Форматирование кода |
| `isort` | `9.0.2` | Сортировка импортов |
| `autoflake` | `2.4.0` | Удаление неиспользуемых импортов |

```bash
make lint mypy
make format
```

`make lint` запускает `pylint` и `black --check`. `make format` исправляет код через `isort`, `black` и `autoflake`.

## Юнит-тесты

Юнит-тесты проверяют доменную модель и разбор JSON без PostgreSQL. Они лежат в `tests/`.

```bash
make test-unit
.venv/bin/pytest -vv -s tests
```

## Интеграционные тесты

Интеграционные тесты проверяют CLI вместе с PostgreSQL. Они лежат в `integration-tests/` и запускаются в Docker Compose.

```bash
make test-integration
```

Локальный `pytest` для этого запуска не нужен: пакет и тесты ставятся внутри образа. Compose поднимает `postgres:10.23-alpine3.16` и контейнер тестов, затем останавливается и удаляет тома.

Контейнер тестов получает переменные `PGHOST=postgres`, `PGPORT=5432`, `PGUSER=postgres`, `PGPASSWORD=postgres`, `PGDATABASE=orgtree_test`.

## CI

Workflow `.github/workflows/ci.yml` запускается на `push` и `pull_request`, если изменились исходники приложения, тесты или файлы, от которых зависят проверки: `orgtree/`, `tests/`, `integration-tests/`, `pyproject.toml`, `Makefile`, `Dockerfile`, `docker-compose.integration-test.yaml`, `.dockerignore` и сам workflow. Правки одной документации CI не запускают. Runner: `ubuntu-26.04`, Python 3.11.

| Job | Что делает |
| --- | --- |
| `Lint` | `pylint`, `black --check` и `mypy` |
| `Unit tests` | юнит-тесты из `tests/` |
| `Integration tests` | интеграционные тесты из `integration-tests/` |

Локально те же проверки:

```bash
make lint mypy
make test-unit
make test-integration
```
