from app.domain.errors import NotFoundError
from app.domain.models import Item
from app.repositories.interfaces import ItemRepository


class ItemService:
    def __init__(self, items: ItemRepository):
        self._items = items

    def create(self, name: str, price_cents: int) -> Item:
        return self._items.add(name, price_cents)

    def get(self, item_id: int) -> Item:
        item = self._items.get(item_id)
        if item is None:
            raise NotFoundError(f"Item {item_id} não encontrado")
        return item

    def list(self) -> list[Item]:
        return self._items.list()

    def update(self, item_id: int, name: str | None, price_cents: int | None) -> Item:
        item = self.get(item_id)
        self._items.update(
            item_id,
            item.name if name is None else name,
            item.price_cents if price_cents is None else price_cents,
        )
        return self.get(item_id)
