# Запуск

[← К оглавлению](../README.md#документация)

CLI должен быть установлен локально или собран в образ. См. [Установка](installation.md).

## Команды

### import

Импортирует организационную структуру из JSON в БД`.

```bash
orgtree import contrib/tree.json
orgtree import < contrib/tree.json
```

### find

Печатает имена коллег по офису по идентификатору сотрудника. Сначала нужен успешный `import`.

```bash
orgtree find 3
```

Справка:

```bash
orgtree --help
orgtree import --help
orgtree find --help
```

## Подключение

Флаг имеет приоритет над переменной окружения. Пароль читается только из `PGPASSWORD`.

| Флаг | Переменная | По умолчанию |
| --- | --- | --- |
| `--host` | `PGHOST` | `127.0.0.1` |
| `--port` | `PGPORT` | `5432` |
| `--user` | `PGUSER` | `postgres` |
| `--db` | `PGDATABASE` | `postgres` |
| | `PGPASSWORD` | `postgres` |


Примеры:

```bash
PGPASSWORD=password orgtree --host 127.0.0.1 --port 5432 --user postgres --db postgres import contrib/tree.json
```

```bash
PGHOST=127.0.0.1 PGPORT=5432 PGUSER=postgres PGDATABASE=postgres PGPASSWORD=password \
  orgtree import contrib/tree.json
```

## PostgreSQL в Docker

```bash
docker run --rm -d \
  --name orgtree-postgres \
  -e POSTGRES_USER=postgres \
  -e POSTGRES_PASSWORD=postgres \
  -e POSTGRES_DB=postgres \
  -p 5433:5432 \
  postgres:10.23-alpine3.16
```

Либо через `make`:

```bash
make postgres
```

Остановить контейнер:

```bash
docker stop orgtree-postgres
```

Либо:

```bash
make stop-postgres
```

Для этой базы укажите порт `5433`:

```bash
orgtree --port 5433 import contrib/tree.json
orgtree --port 5433 find 3
```

## CLI в Docker

Запускайте контейнер с `--network host`, чтобы он видел те же `127.0.0.1` и порты, что и локальный запуск.

```bash
docker run --rm --network host orgtree --help
docker run --rm -i --network host orgtree --port 5433 import < contrib/tree.json
docker run --rm --network host orgtree --port 5433 find 3
```

Пароль, если он не `postgres`, передайте через `-e PGPASSWORD=...` или `--env-file .env`.
