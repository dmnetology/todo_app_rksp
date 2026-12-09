class BusinessError(Exception):
    """Базовое бизнес-исключение с машиночитаемым кодом ошибки."""

    error_code: str = "BUSINESS_ERROR"

    def __init__(self, detail: str) -> None:
        super().__init__(detail)
        self.detail = detail


class NotFoundError(BusinessError):
    """Объект не найден либо не принадлежит текущему пользователю."""

    error_code = "NOT_FOUND"

    def __init__(self, entity: str, entity_id: int | str) -> None:
        super().__init__(f"{entity} with id {entity_id} not found")
        self.entity = entity
        self.entity_id = entity_id


class ConflictError(BusinessError):
    """Конфликт уникальности или состояния."""

    error_code = "CONFLICT"

    def __init__(self, field: str, message: str) -> None:
        super().__init__(message)
        self.field = field


class InvalidTransitionError(BusinessError):
    """Недопустимый переход статуса бизнес-сущности."""

    error_code = "INVALID_TRANSITION"

    def __init__(self, entity: str, from_status: str, to_status: str) -> None:
        super().__init__(
            f"Invalid {entity} status transition: {from_status} → {to_status}"
        )
        self.entity = entity
        self.from_status = from_status
        self.to_status = to_status
