from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime
from uuid import UUID, uuid4

from .errors import InvalidItemError

NAME_MAX_LENGTH = 100
DESCRIPTION_MAX_LENGTH = 1000


def _utcnow() -> datetime:
    return datetime.now(UTC)


def _clean_name(name: str) -> str:
    cleaned = name.strip()
    if not cleaned:
        raise InvalidItemError("Le nom ne peut pas être vide")
    if len(cleaned) > NAME_MAX_LENGTH:
        raise InvalidItemError(f"Le nom dépasse {NAME_MAX_LENGTH} caractères")
    return cleaned


def _clean_description(description: str | None) -> str | None:
    if description is None:
        return None
    cleaned = description.strip()
    if len(cleaned) > DESCRIPTION_MAX_LENGTH:
        raise InvalidItemError(f"La description dépasse {DESCRIPTION_MAX_LENGTH} caractères")
    return cleaned or None


@dataclass(slots=True, eq=False)
class Item:
    """Entité métier : identifiée par son `id`, indépendante de tout stockage."""

    id: UUID
    name: str
    description: str | None
    created_at: datetime
    updated_at: datetime

    @classmethod
    def create(
        cls, name: str, description: str | None = None, *, now: datetime | None = None
    ) -> Item:
        timestamp = now or _utcnow()
        return cls(
            id=uuid4(),
            name=_clean_name(name),
            description=_clean_description(description),
            created_at=timestamp,
            updated_at=timestamp,
        )

    def update(self, name: str, description: str | None, *, now: datetime | None = None) -> None:
        self.name = _clean_name(name)
        self.description = _clean_description(description)
        self.updated_at = now or _utcnow()

    def __eq__(self, other: object) -> bool:
        return isinstance(other, Item) and other.id == self.id

    def __hash__(self) -> int:
        return hash(self.id)
