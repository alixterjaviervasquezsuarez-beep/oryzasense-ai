from datetime import datetime, timezone
from typing import Any, Dict, Optional

from fastapi import FastAPI, HTTPException, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse


class AppException(Exception):
    """Base application exception with HTTP status code and machine-readable code."""

    def __init__(
        self,
        message: str,
        status_code: int = status.HTTP_400_BAD_REQUEST,
        code: str = "APP_ERROR",
        details: Optional[Dict[str, Any]] = None,
    ) -> None:
        self.message = message
        self.status_code = status_code
        self.code = code
        self.details = details or {}
        super().__init__(message)


class NotFoundException(AppException):
    def __init__(self, resource: str = "Resource", resource_id: Any = None) -> None:
        detail = f"{resource} no encontrado" if resource_id is None else f"{resource} ({resource_id}) no encontrado"
        super().__init__(message=detail, status_code=status.HTTP_404_NOT_FOUND, code="NOT_FOUND")


class UnauthorizedException(AppException):
    def __init__(self, message: str = "Credenciales inválidas o token expirado") -> None:
        super().__init__(message=message, status_code=status.HTTP_401_UNAUTHORIZED, code="UNAUTHORIZED")


class ForbiddenException(AppException):
    def __init__(self, message: str = "No tienes permisos para realizar esta acción") -> None:
        super().__init__(message=message, status_code=status.HTTP_403_FORBIDDEN, code="FORBIDDEN")


class ConflictException(AppException):
    def __init__(self, message: str = "El recurso ya existe") -> None:
        super().__init__(message=message, status_code=status.HTTP_409_CONFLICT, code="CONFLICT")


class BadRequestException(AppException):
    def __init__(self, message: str = "Solicitud inválida", details: Optional[Dict[str, Any]] = None) -> None:
        super().__init__(
            message=message,
            status_code=status.HTTP_400_BAD_REQUEST,
            code="BAD_REQUEST",
            details=details,
        )


def _error_payload(
    message: str,
    code: str,
    status_code: int,
    details: Any = None,
) -> Dict[str, Any]:
    payload: Dict[str, Any] = {
        "detail": message,
        "code": code,
        "status_code": status_code,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
    if details:
        payload["errors"] = details
    return payload


def register_exception_handlers(app: FastAPI) -> None:
    """Register centralized exception handlers on the FastAPI instance."""

    @app.exception_handler(AppException)
    async def app_exception_handler(_request: Request, exc: AppException) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content=_error_payload(exc.message, exc.code, exc.status_code, exc.details),
        )

    @app.exception_handler(HTTPException)
    async def http_exception_handler(_request: Request, exc: HTTPException) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content=_error_payload(str(exc.detail), "HTTP_ERROR", exc.status_code),
        )

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        _request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content=_error_payload(
                "Error de validación en los datos enviados",
                "VALIDATION_ERROR",
                status.HTTP_422_UNPROCESSABLE_ENTITY,
                details=exc.errors(),
            ),
        )

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(_request: Request, exc: Exception) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=_error_payload(
                "Error interno del servidor",
                "INTERNAL_SERVER_ERROR",
                status.HTTP_500_INTERNAL_SERVER_ERROR,
                details={"reason": str(exc)},
            ),
        )
