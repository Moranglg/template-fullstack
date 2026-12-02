from types import TracebackType
from typing import Self

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from ...application.ports import ItemRepository
from .item_repository import SqlAlchemyItemRepository


class SqlAlchemyUnitOfWork:
    """Adapter du port `UnitOfWork` : une session SQLAlchemy par bloc `async with`."""

    def __init__(self, session_factory: async_sessionmaker[AsyncSession]) -> None:
        self._session_factory = session_factory
        self._session: AsyncSession | None = None
        self._items: SqlAlchemyItemRepository | None = None

    @property
    def items(self) -> ItemRepository:
        if self._items is None:
            raise RuntimeError("UnitOfWork utilisée hors d'un bloc `async with`")
        return self._items

    async def __aenter__(self) -> Self:
        self._session = self._session_factory()
        self._items = SqlAlchemyItemRepository(self._session)
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        if self._session is None:
            return
        # Fermer la session annule tout ce qui n'a pas été commité.
        await self._session.close()
        self._session = None
        self._items = None

    async def commit(self) -> None:
        if self._session is None:
            raise RuntimeError("UnitOfWork utilisée hors d'un bloc `async with`")
        await self._session.commit()
