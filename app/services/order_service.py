"""Reglas de negocio del pedido. Única fuente de verdad para precios y totales."""

from app.domain.exceptions import EmptyCartError, InvalidQuantityError, ItemNotFoundError
from app.domain.models import MenuItem, Order
from app.domain.repository import MenuRepository, OrderRepository, SessionRepository


class OrderService:
    def __init__(
        self,
        menu: MenuRepository,
        sessions: SessionRepository,
        orders: OrderRepository,
    ):
        self._menu = menu
        self._sessions = sessions
        self._orders = orders

    def list_menu(self) -> list[MenuItem]:
        return self._menu.list_items()

    def add_item(self, phone: str, item_id: int, quantity: int = 1) -> MenuItem:
        item = self._menu.get_item(item_id)
        if item is None:
            raise ItemNotFoundError(item_id)
        if quantity < 1:
            raise InvalidQuantityError(quantity)
        cart = self._sessions.get_session(phone).cart
        cart[item_id] = cart.get(item_id, 0) + quantity
        return item

    def cart_items(self, phone: str) -> list[tuple[MenuItem, int]]:
        cart = self._sessions.get_session(phone).cart
        return [(self._menu.get_item(item_id), qty) for item_id, qty in cart.items()]

    def cart_total(self, phone: str) -> float:
        return sum(item.price * qty for item, qty in self.cart_items(phone))

    def confirm(self, phone: str) -> Order:
        session = self._sessions.get_session(phone)
        if not session.cart:
            raise EmptyCartError()
        order = self._orders.create_order(
            phone=phone, items=dict(session.cart), total=self.cart_total(phone)
        )
        session.cart.clear()
        return order

    def cancel(self, phone: str) -> None:
        self._sessions.get_session(phone).cart.clear()
