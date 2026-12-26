import sys
from typing import NoReturn

from pydantic import ValidationError


def exit_error(message: str) -> NoReturn:
    """Печатает сообщение об ошибке в stderr и завершает процесс с кодом 1."""

    print(f"Ошибка: {message}", file=sys.stderr)
    sys.exit(1)


def exit_validation_error(error: ValidationError, title: str) -> NoReturn:
    """Печатает заголовок и список ошибок валидации,
    затем завершает процесс с кодом 1.
    """

    lines = [title]

    for err in error.errors(include_input=False, include_url=False):
        loc = ".".join(str(x) for x in err["loc"]) or "<root>"
        lines.append(f"  - {loc}: {err['msg']}")

    exit_error("\n".join(lines))
