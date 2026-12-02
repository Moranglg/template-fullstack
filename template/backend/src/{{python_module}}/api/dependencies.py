"""Composition root : branche les adapters d'infrastructure sur les ports.

C'est le seul endroit (avec main.py) qui connaît à la fois les cas d'usage et
leurs implémentations concrètes. Les tests remplacent ces fonctions via
`app.dependency_overrides`.
"""

from typing import Annotated

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from ..application.items import CreateItem, DeleteItem, GetItem, ListItems, UpdateItem
from ..application.ports import (
    AuthenticatedUser,
    AuthUnavailableError,
    InvalidTokenError,
    TokenVerifier,
    UnitOfWork,
)
from ..infrastructure.db.unit_of_work import SqlAlchemyUnitOfWork

# --- Ports -------------------------------------------------------------------


def get_uow(request: Request) -> UnitOfWork:
    return SqlAlchemyUnitOfWork(request.app.state.session_factory)


def get_token_verifier(request: Request) -> TokenVerifier:
    verifier: TokenVerifier = request.app.state.token_verifier
    return verifier


UnitOfWorkDep = Annotated[UnitOfWork, Depends(get_uow)]

# --- Authentification ----------------------------------------------------------

_bearer = HTTPBearer(auto_error=False)


def _unauthorized(detail: str) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail=detail,
        headers={"WWW-Authenticate": "Bearer"},
    )


async def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer)],
    verifier: Annotated[TokenVerifier, Depends(get_token_verifier)],
) -> AuthenticatedUser:
    if credentials is None:
        raise _unauthorized("Token d'accès manquant")
    try:
        return await verifier.verify(credentials.credentials)
    except InvalidTokenError as exc:
        raise _unauthorized("Token d'accès invalide") from exc
    except AuthUnavailableError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Service d'authentification indisponible",
        ) from exc


CurrentUser = Annotated[AuthenticatedUser, Depends(get_current_user)]

# --- Cas d'usage ---------------------------------------------------------------


def get_create_item(uow: UnitOfWorkDep) -> CreateItem:
    return CreateItem(uow)


def get_get_item(uow: UnitOfWorkDep) -> GetItem:
    return GetItem(uow)


def get_list_items(uow: UnitOfWorkDep) -> ListItems:
    return ListItems(uow)


def get_update_item(uow: UnitOfWorkDep) -> UpdateItem:
    return UpdateItem(uow)


def get_delete_item(uow: UnitOfWorkDep) -> DeleteItem:
    return DeleteItem(uow)
