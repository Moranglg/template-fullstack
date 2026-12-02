from uuid import UUID

from ..errors import DomainValidationError, NotFoundError


class InvalidItemError(DomainValidationError):
    pass


class ItemNotFoundError(NotFoundError):
    def __init__(self, item_id: UUID) -> None:
        super().__init__(f"Item {item_id} introuvable")
        self.item_id = item_id
