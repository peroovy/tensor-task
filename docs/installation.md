# Установка

[← К оглавлению](../README.md#документация)

## Требования

Для запуска:

- Python 3.11 или новее
- PostgreSQL 10
- Docker, если CLI или PostgreSQL запускаются в контейнере

Для разработки дополнительно:

- extra `dev` из `pyproject.toml`
- Docker и Docker Compose для интеграционных тестов

Для изолированной установки CLI удобен [pipx](https://pipx.pypa.io/). Без него достаточно `pip` илм виртуального окружения.

## Исходники

```bash
git clone https://github.com/peroovy/tensor-task.git
cd tensor-task
```

## CLI

Через `pipx`:

```bash
pipx install .
orgtree --help
```

Через виртуальное окружение:

```bash
python3 -m venv .venv
.venv/bin/pip install .
.venv/bin/orgtree --help
```

Также виртуальное окружение можно сделать с помощью make:

```bash
make venv dep
.venv/bin/orgtree --help
```

## Зависимости для разработки

```bash
make venv
make dev-dep
```

Либо без `make`:

```bash
python3 -m venv .venv
.venv/bin/pip install --upgrade pip
.venv/bin/pip install -e ".[dev]"
```

## Образ Docker

```bash
docker build -t orgtree .
```

## Удаление

```bash
pipx uninstall orgtree
```

Если пакет ставился через pip:

```bash
pip uninstall orgtree
```

Если собирался Docker:

```bash
docker rmi orgtree
```

Дальше: [Запуск](running.md).
