from argparse import Namespace

from orgtree.infrastructure.db.connection import DatabaseConfig


def create_database_config(args: Namespace) -> DatabaseConfig:
    """Собирает параметры подключения к PostgreSQL из разобранных аргументов CLI."""

    return DatabaseConfig(
        host=args.host,
        port=args.port,
        dbname=args.db,
        user=args.user,
        password=args.password,
    )
