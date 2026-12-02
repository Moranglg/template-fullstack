from collections.abc import Sequence
from typing import Protocol
from uuid import UUID

from ...domain.items import Item


class ItemRepository(Protocol):
    """Port de persistance des items (implémenté dans infrastructure/db)."""

    async def add(self, item: Item) -> None: ...

    async def get(self, item_id: UUID) -> Item | None: ...

    async def list_page(self, *, limit: int, offset: int) -> Sequence[Item]: ...

    async def count(self) -> int: ...

    async def update(self, item: Item) -> None: ...

    async def delete(self, item_id: UUID) -> bool:
        """Supprime l'item ; renvoie False s'il n'existait pas."""
        ...
