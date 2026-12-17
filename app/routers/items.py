import logging

from fastapi import APIRouter, HTTPException, Path, Query
from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/items", tags=["items"])
fake_db = {1: {"name": "Foo", "price": 50.2}}


class Item(BaseModel):
    name: str = Field(..., title="Название", examples=["Телефон"])
    price: float = Field(..., gt=0, title="Цена", examples=[199.99])
    is_offer: bool | None = Field(None, title="Акционный товар")


@router.get("/{item_id}", summary="Получить товар", responses={404: {"description": "Товар не найден"}})
def read_item(
    item_id: int = Path(..., title="ID товара", ge=1),
    q: str | None = Query(None, title="Поисковый запрос", max_length=50),
):
    if item_id not in fake_db:
        logger.warning("Товар %s не найден", item_id)
        raise HTTPException(status_code=404, detail="Item not found")
    logger.info("Получен товар %s", item_id)
    return {"item_id": item_id, "item": fake_db[item_id], "q": q}


def check_name(name: str, item_id: int | None = None):
    for current_id, current_item in fake_db.items():
        if current_id != item_id and current_item["name"].casefold() == name.casefold():
            logger.warning("Имя товара уже занято: %s", name)
            raise HTTPException(status_code=409, detail="Item name already exists")


@router.post("/", response_model=Item, summary="Создать товар")
def create_item(item: Item):
    check_name(item.name)
    item_id = max(fake_db, default=0) + 1
    fake_db[item_id] = item.model_dump()
    logger.info("Создан товар %s", item_id)
    return item


@router.put("/{item_id}", response_model=Item, summary="Обновить товар")
def update_item(item: Item, item_id: int = Path(..., title="ID товара", ge=1)):
    if item_id not in fake_db:
        logger.warning("Товар %s не найден", item_id)
        raise HTTPException(status_code=404, detail="Item not found")
    check_name(item.name, item_id)
    fake_db[item_id] = item.model_dump()
    logger.info("Обновлён товар %s", item_id)
    return item
