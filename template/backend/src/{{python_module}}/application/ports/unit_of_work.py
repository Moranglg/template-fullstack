from types import TracebackType
from typing import Protocol, Self

from .items import ItemRepository


class UnitOfWork(Protocol):
    """Délimite une transaction et donne accès aux repositories.

    Usage :
        async with uow:
            await uow.items.add(item)
            await uow.commit()

    Sans `commit()`, tout est annulé à la sortie du bloc.
    """

    @property
    def items(self) -> ItemRepository: ...

    async def __aenter__(self) -> Self: ...

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None: ...

    async def commit(self) -> None: ...
