"""Puertos de persistencia (patrón Repository, segregados por interfaz).

La lógica de negocio depende de estos protocolos, no de una implementación
concreta: hoy persistimos en memoria, mañana SQLite/Postgres sin tocar servicios.
"""

from typing import Protocol

from app.domain.models import MenuItem, Order, Session


class MenuRepository(Protocol):
    def get_item(self, item_id: int) -> MenuItem | None: ...

    def list_items(self) -> list[MenuItem]: ...


class SessionRepository(Protocol):
    def get_session(self, phone: str) -> Session:
        """Devuelve la sesión del teléfono, creándola si no existe."""
        ...


class OrderRepository(Protocol):
    def create_order(self, phone: str, items: dict[int, int], total: float) -> Order: ...

    def list_orders(self) -> list[Order]: ...
