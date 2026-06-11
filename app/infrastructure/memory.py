"""Implementación en memoria de los repositorios (ideal para el MVP)."""

from itertools import count

from app.domain.models import MenuItem, Order, Session

DEFAULT_MENU = [
    MenuItem(1, "Empanada de carne", 800),
    MenuItem(2, "Pizza muzzarella", 7500),
    MenuItem(3, "Hamburguesa completa", 6500),
    MenuItem(4, "Gaseosa 500ml", 1500),
]


class InMemoryStore:
    """Una sola clase que satisface MenuRepository, SessionRepository y OrderRepository."""

    def __init__(self, menu: list[MenuItem] | None = None):
        self._menu = {item.id: item for item in (menu or DEFAULT_MENU)}
        self._sessions: dict[str, Session] = {}
        self._orders: list[Order] = []
        self._order_ids = count(1)

    # MenuRepository
    def get_item(self, item_id: int) -> MenuItem | None:
        return self._menu.get(item_id)

    def list_items(self) -> list[MenuItem]:
        return list(self._menu.values())

    # SessionRepository
    def get_session(self, phone: str) -> Session:
        if phone not in self._sessions:
            self._sessions[phone] = Session(phone=phone)
        return self._sessions[phone]

    # OrderRepository
    def create_order(self, phone: str, items: dict[int, int], total: float) -> Order:
        order = Order(id=next(self._order_ids), phone=phone, items=items, total=total)
        self._orders.append(order)
        return order

    def list_orders(self) -> list[Order]:
        return list(self._orders)

    def reset(self) -> None:
        """Limpia sesiones y pedidos (usado en tests)."""
        self._sessions.clear()
        self._orders.clear()
        self._order_ids = count(1)
