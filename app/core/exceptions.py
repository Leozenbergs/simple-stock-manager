from __future__ import annotations

from http import HTTPStatus


class AppException(Exception):
    def __init__(self, message: str, status_code: int = HTTPStatus.BAD_REQUEST) -> None:
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)


class NotFoundException(AppException):
    def __init__(self, resource: str, identifier: str | int) -> None:
        super().__init__(
            message=f"{resource} com identificador '{identifier}' não encontrado(a)",
            status_code=HTTPStatus.NOT_FOUND,
        )


class ConflictException(AppException):
    def __init__(self, message: str) -> None:
        super().__init__(message=message, status_code=HTTPStatus.CONFLICT)


class InsufficientStockException(AppException):
    def __init__(self, product_name: str, available: int, requested: int) -> None:
        super().__init__(
            message=(
                f"Estoque insuficiente para '{product_name}': "
                f"disponível={available}, solicitado={requested}"
            ),
            status_code=HTTPStatus.UNPROCESSABLE_ENTITY,
        )
