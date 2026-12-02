from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True, slots=True)
class AuthenticatedUser:
    subject: str
    username: str | None
    roles: frozenset[str]


class InvalidTokenError(Exception):
    """Le token est absent, expiré, mal signé ou destiné à un autre service."""


class AuthUnavailableError(Exception):
    """Le fournisseur d'identité ne répond pas : impossible de vérifier le token."""


class TokenVerifier(Protocol):
    """Port d'authentification (implémenté par infrastructure/auth/keycloak.py)."""

    async def verify(self, token: str) -> AuthenticatedUser: ...
