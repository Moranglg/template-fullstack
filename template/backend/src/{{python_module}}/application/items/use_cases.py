from collections.abc import Sequence
from dataclasses import dataclass
from uuid import UUID

from ...domain.items import Item, ItemNotFoundError
from ..ports import UnitOfWork

MAX_PAGE_SIZE = 100


@dataclass(frozen=True, slots=True)
class CreateItemCommand:
    name: str
    description: str | None = None


@dataclass(frozen=True, slots=True)
class UpdateItemCommand:
    item_id: UUID
    name: str
    description: str | None = None


@dataclass(frozen=True, slots=True)
class ItemPage:
    items: Sequence[Item]
    total: int
    limit: int
    offset: int


class CreateItem:
    def __init__(self, uow: UnitOfWork) -> None:
        self._uow = uow

    async def execute(self, command: CreateItemCommand) -> Item:
        item = Item.create(command.name, command.description)
        async with self._uow as uow:
            await uow.items.add(item)
            await uow.commit()
        return item


class GetItem:
    def __init__(self, uow: UnitOfWork) -> None:
        self._uow = uow

    async def execute(self, item_id: UUID) -> Item:
        async with self._uow as uow:
            item = await uow.items.get(item_id)
        if item is None:
            raise ItemNotFoundError(item_id)
        return item


class ListItems:
    def __init__(self, uow: UnitOfWork) -> None:
        self._uow = uow

    async def execute(self, *, limit: int = 20, offset: int = 0) -> ItemPage:
        limit = min(max(limit, 1), MAX_PAGE_SIZE)
        offset = max(offset, 0)
        async with self._uow as uow:
            items = await uow.items.list_page(limit=limit, offset=offset)
            total = await uow.items.count()
        return ItemPage(items=items, total=total, limit=limit, offset=offset)


class UpdateItem:
    def __init__(self, uow: UnitOfWork) -> None:
        self._uow = uow

    async def execute(self, command: UpdateItemCommand) -> Item:
        async with self._uow as uow:
            item = await uow.items.get(command.item_id)
            if item is None:
                raise ItemNotFoundError(command.item_id)
            item.update(command.name, command.description)
            await uow.items.update(item)
            await uow.commit()
        return item


class DeleteItem:
    def __init__(self, uow: UnitOfWork) -> None:
        self._uow = uow

    async def execute(self, item_id: UUID) -> None:
        async with self._uow as uow:
            if not await uow.items.delete(item_id):
                raise ItemNotFoundError(item_id)
            await uow.commit()
