from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status

from ...application.items import (
    CreateItem,
    CreateItemCommand,
    DeleteItem,
    GetItem,
    ListItems,
    UpdateItem,
    UpdateItemCommand,
)
from ...application.items.use_cases import MAX_PAGE_SIZE
from ..dependencies import (
    get_create_item,
    get_current_user,
    get_delete_item,
    get_get_item,
    get_list_items,
    get_update_item,
)
from ..schemas.items import ItemPageRead, ItemRead, ItemWrite

# Toutes les routes exigent un access token Keycloak valide.
router = APIRouter(prefix="/items", tags=["items"], dependencies=[Depends(get_current_user)])


@router.get("")
async def list_items(
    use_case: Annotated[ListItems, Depends(get_list_items)],
    limit: Annotated[int, Query(ge=1, le=MAX_PAGE_SIZE)] = 20,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> ItemPageRead:
    page = await use_case.execute(limit=limit, offset=offset)
    return ItemPageRead.model_validate(page, from_attributes=True)


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_item(
    body: ItemWrite, use_case: Annotated[CreateItem, Depends(get_create_item)]
) -> ItemRead:
    item = await use_case.execute(CreateItemCommand(name=body.name, description=body.description))
    return ItemRead.model_validate(item)


@router.get("/{item_id}")
async def get_item(item_id: UUID, use_case: Annotated[GetItem, Depends(get_get_item)]) -> ItemRead:
    return ItemRead.model_validate(await use_case.execute(item_id))


@router.put("/{item_id}")
async def update_item(
    item_id: UUID, body: ItemWrite, use_case: Annotated[UpdateItem, Depends(get_update_item)]
) -> ItemRead:
    item = await use_case.execute(
        UpdateItemCommand(item_id=item_id, name=body.name, description=body.description)
    )
    return ItemRead.model_validate(item)


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_item(
    item_id: UUID, use_case: Annotated[DeleteItem, Depends(get_delete_item)]
) -> None:
    await use_case.execute(item_id)
