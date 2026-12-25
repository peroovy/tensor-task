# Архитектура приложения

[← К оглавлению](../README.md#документация)

Код приложения лежит в каталоге [`orgtree/`](../orgtree).

## Слои

### Зависимости

Зависимости направлены сверху вниз. Нижний слой не вызывает верхний.

```mermaid
flowchart TB
  cli[CLI]
  application[Application]
  domain[Domain]
  infrastructure[Infrastructure]

  cli --> application
  cli --> infrastructure
  application --> domain
  application --> infrastructure
  infrastructure --> domain
```

`CLI` читает команды пользователя и вызывает сценарии из `Application`.
`Application` координирует бизнес-правила из `Domain` и работу с БД и JSON (`Infrastructure`) и возвращает результат в `CLI`.
`CLI` также обрабатывает ошибки зависимых слоёв и формирует сообщения для пользователя.

**Примечание.** `Application` зависит от `Infrastructure`. Это осознанный прагматичный выбор ради снижения лишних абстракций.
В приложении используется единственная БД, а корректность работы с ней проверяют интеграционные тесты.

### CLI

Интерфейс командной строки. 

Каталог: [`orgtree/cli/`](../orgtree/cli).

- [`parser.py`](../orgtree/cli/parser.py) - парсинг аргументов командной строки
- [`commands.py`](../orgtree/cli/commands.py) - обработчики команд
- [`config.py`](../orgtree/cli/config.py) - сборка конфигураций из окружения
- [`formatters.py`](../orgtree/cli/formatters.py) - форматирование данных для сообщений пользователю
- [`error_handlers.py`](../orgtree/cli/error_handlers.py) - обработчики ошибок

### Application

Пользовательские сценарии. 

Каталог: [`orgtree/application/`](../orgtree/application).

- [`services.py`](../orgtree/application/services.py) - варианты использования приложения
- [`errors.py`](../orgtree/application/errors.py) - сценарные ошибки

### Domain

Бизнес-правила и модель предметной области. 

Каталог: [`orgtree/domain/`](../orgtree/domain).

- [`node.py`](../orgtree/domain/node.py) - узел организационной структуры
- [`hierarchy.py`](../orgtree/domain/hierarchy.py) - инварианты иерархии
- [`errors.py`](../orgtree/domain/errors.py) - ошибки бизнес-логики

### Infrastructure

Работа с внешними системами. 

Каталог: [`orgtree/infrastructure/`](../orgtree/infrastructure).

- [`json.py`](../orgtree/infrastructure/json.py) - чтение, проверка JSON и преобразование в доменную модель
- [`db/versions`](../orgtree/infrastructure/db/versions) - SQL-миграции
- [`db/connection.py`](../orgtree/infrastructure/db/connection.py) - подключение к БД
- [`db/schema.py`](../orgtree/infrastructure/db/schema.py) - миграции схемы
- [`db/queries.py`](../orgtree/infrastructure/db/queries.py) - запросы к данным
- [`db/errors.py`](../orgtree/infrastructure/db/errors.py) - ошибки БД

## Доменная модель

### Структура организации

Организационная структура - лес узлов. Каждый узел описан моделью `Node`.

| Атрибут | Свойство |
| --- | --- |
| `id` | Идентификатор узла |
| `parent_id` | Идентификатор родителя. У корневого офиса значение `null` |
| `name` | Название офиса или отдела либо имя сотрудника |
| `type` | Тип узла |

Типы узлов `NodeType`:

| Значение | Узел |
| --- | --- |
| `1` | Офис |
| `2` | Отдел |
| `3` | Сотрудник |

### Инварианты

Список узлов образует корректную иерархию, если выполняются правила:

- идентификаторы узлов уникальны, родители существуют, циклов нет
- корни иерархии - офисы, и только они
- корней может быть несколько
- у офиса нет родителя
- родитель отдела - офис или другой отдел
- родитель сотрудника - только отдел

Пример корректного леса:

```mermaid
flowchart TB
  office1["Офис<br/>id=1<br/>parent_id=null"]
  dept2["Отдел<br/>id=2<br/>parent_id=1"]
  dept3["Отдел<br/>id=3<br/>parent_id=2"]
  emp4["Сотрудник<br/>id=4<br/>parent_id=3"]
  emp5["Сотрудник<br/>id=5<br/>parent_id=2"]
  dept6["Отдел<br/>id=6<br/>parent_id=1"]
  emp7["Сотрудник<br/>id=7<br/>parent_id=6"]

  office8["Офис<br/>id=8<br/>parent_id=null"]
  dept9["Отдел<br/>id=9<br/>parent_id=8"]
  emp10["Сотрудник<br/>id=10<br/>parent_id=9"]

  office1 --> dept2
  dept2 --> dept3
  dept3 --> emp4
  dept2 --> emp5
  office1 --> dept6
  dept6 --> emp7

  office8 --> dept9
  dept9 --> emp10
```

## Хранение в БД

### Драйвер

Данные хранятся в PostgreSQL 10. Запросы выполняются через `psycopg`.

### Схема

Схема создаётся миграциями из `infrastructure/db/versions`. Номер версии берётся из префикса имени файла. Каждая миграция выполняется в отдельной транзакции и обновляет `schema_version`.

Таблица `nodes`:

| Поле | Тип | Ограничения |
| --- | --- | --- |
| `id` | `BIGINT` | `PRIMARY KEY` |
| `parent_id` | `BIGINT` | может быть `NULL` |
| `name` | `TEXT` | `NOT NULL` |
| `type` | `INTEGER` | `NOT NULL` |

По `parent_id` создан индекс `nodes_parent_id_idx` для обхода поддерева при поиске.

Дополнительные ограничения таблицы не создаются: инварианты проверяет приложение, а работа с БД идёт через `orgtree`.

Таблица `schema_version`:

| Поле | Тип | Ограничения |
| --- | --- | --- |
| `id` | `SMALLINT` | `PRIMARY KEY`, `CHECK (id = 1)` |
| `version_num` | `INTEGER` | `NOT NULL` |

В таблице одна строка с `id = 1`. В ней хранится номер последней применённой миграции. При создании записывается `version_num = 0`.
