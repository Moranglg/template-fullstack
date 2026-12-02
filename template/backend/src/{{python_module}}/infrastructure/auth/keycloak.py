import asyncio
from collections.abc import Mapping
from typing import Any, Protocol, cast

import jwt
from jwt.exceptions import PyJWKClientConnectionError, PyJWKClientError

from ...application.ports import AuthenticatedUser, AuthUnavailableError, InvalidTokenError


class SigningKeySource(Protocol):
    """Fournit la clé publique qui a signé un token (`jwt.PyJWKClient` en production)."""

    def get_signing_key_from_jwt(self, token: str) -> jwt.PyJWK: ...


class KeycloakTokenVerifier:
    """Adapter du port `TokenVerifier` : valide les access tokens Keycloak (RS256 + JWKS).

    Les clés publiques sont téléchargées au premier appel puis mises en cache :
    l'API démarre même si Keycloak n'est pas encore prêt.
    """

    def __init__(
        self,
        *,
        jwks_url: str,
        issuer: str,
        audience: str,
        key_source: SigningKeySource | None = None,
    ) -> None:
        self._issuer = issuer
        self._audience = audience
        self._jwks: SigningKeySource = key_source or jwt.PyJWKClient(
            jwks_url, cache_keys=True, lifespan=3600, timeout=5
        )

    async def verify(self, token: str) -> AuthenticatedUser:
        try:
            # PyJWKClient fait des appels HTTP bloquants : on les sort de la boucle asyncio.
            signing_key = await asyncio.to_thread(self._jwks.get_signing_key_from_jwt, token)
        except PyJWKClientConnectionError as exc:
            raise AuthUnavailableError("Keycloak injoignable") from exc
        except (PyJWKClientError, jwt.DecodeError) as exc:
            raise InvalidTokenError(str(exc)) from exc

        try:
            claims: dict[str, Any] = jwt.decode(
                token,
                signing_key.key,
                algorithms=["RS256"],
                audience=self._audience,
                issuer=self._issuer,
                options={"require": ["exp", "iat", "iss", "aud"]},
                leeway=10,
            )
        except jwt.InvalidTokenError as exc:
            raise InvalidTokenError(str(exc)) from exc

        return _to_user(claims)


def _to_user(claims: Mapping[str, Any]) -> AuthenticatedUser:
    username = claims.get("preferred_username")
    return AuthenticatedUser(
        subject=str(claims.get("sub", "")),
        username=username if isinstance(username, str) else None,
        roles=_realm_roles(claims),
    )


def _realm_roles(claims: Mapping[str, Any]) -> frozenset[str]:
    """Rôles du realm (`realm_access.roles`) ; tout ce qui n'a pas la forme attendue est ignoré."""
    realm_access: object = claims.get("realm_access")
    if not isinstance(realm_access, Mapping):
        return frozenset()
    roles: object = cast(Mapping[str, object], realm_access).get("roles")
    if not isinstance(roles, list):
        return frozenset()
    return frozenset(role for role in cast(list[object], roles) if isinstance(role, str))
