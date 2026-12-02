from collections.abc import Sequence
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from ...domain.items import Item, ItemNotFoundError
from .mappers import copy_item_to_model, item_to_entity, item_to_model
from .models import ItemModel


class SqlAlchemyItemRepository:
    """Adapter du port `ItemRepository`. Le commit est l'affaire de la UnitOfWork."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def add(self, item: Item) -> None:
        self._session.add(item_to_model(item))

    async def get(self, item_id: UUID) -> Item | None:
        model = await self._session.get(ItemModel, item_id)
        return item_to_entity(model) if model is not None else None

    async def list_page(self, *, limit: int, offset: int) -> Sequence[Item]:
        stmt = (
            select(ItemModel)
            .order_by(ItemModel.created_at.desc(), ItemModel.id)
            .limit(limit)
            .offset(offset)
        )
        models = await self._session.scalars(stmt)
        return [item_to_entity(model) for model in models]

    async def count(self) -> int:
        total = await self._session.scalar(select(func.count()).select_from(ItemModel))
        return total or 0

    async def update(self, item: Item) -> None:
        model = await self._session.get(ItemModel, item.id)
        if model is None:
            raise ItemNotFoundError(item.id)
        copy_item_to_model(item, model)

    async def delete(self, item_id: UUID) -> bool:
        model = await self._session.get(ItemModel, item_id)
        if model is None:
            return False
        await self._session.delete(model)
        # Sans flush, l'objet resterait visible dans la session jusqu'au commit.
        await self._session.flush()
        return True
