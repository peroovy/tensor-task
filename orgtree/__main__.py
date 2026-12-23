from orgtree.cli.commands import create_command_handler
from orgtree.cli.parser import parse_args


def main() -> None:
    """Запускает команду CLI."""

    args = parse_args()
    create_command_handler(args.command)(args)


if __name__ == "__main__":
    main()
