from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from ..domain.errors import DomainValidationError, NotFoundError


def register_error_handlers(app: FastAPI) -> None:
    """Traduit les erreurs métier en réponses HTTP (le domaine ignore tout de HTTP)."""

    @app.exception_handler(NotFoundError)
    async def handle_not_found(_: Request, exc: NotFoundError) -> JSONResponse:
        return JSONResponse(status_code=status.HTTP_404_NOT_FOUND, content={"detail": str(exc)})

    @app.exception_handler(DomainValidationError)
    async def handle_validation(_: Request, exc: DomainValidationError) -> JSONResponse:
        # 422, comme les erreurs de validation Pydantic de FastAPI.
        return JSONResponse(status_code=422, content={"detail": str(exc)})
