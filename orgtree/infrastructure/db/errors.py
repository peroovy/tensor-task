class DatabaseError(Exception):
    """Ошибка доступа к базе данных или выполнения SQL-запроса."""

    def __init__(self, message: str) -> None:
        """Сохраняет текст ошибки базы данных."""

        super().__init__(message)
