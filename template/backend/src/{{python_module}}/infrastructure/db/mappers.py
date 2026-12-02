from ...domain.items import Item
from .models import ItemModel


def item_to_entity(model: ItemModel) -> Item:
    return Item(
        id=model.id,
        name=model.name,
        description=model.description,
        created_at=model.created_at,
        updated_at=model.updated_at,
    )


def item_to_model(item: Item) -> ItemModel:
    return ItemModel(
        id=item.id,
        name=item.name,
        description=item.description,
        created_at=item.created_at,
        updated_at=item.updated_at,
    )


def copy_item_to_model(item: Item, model: ItemModel) -> None:
    model.name = item.name
    model.description = item.description
    model.updated_at = item.updated_at
