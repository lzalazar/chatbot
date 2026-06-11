"""Entidades del dominio."""

from dataclasses import dataclass, field


@dataclass(frozen=True)
class MenuItem:
    id: int
    name: str
    price: float


@dataclass
class Session:
    """Estado conversacional de un cliente (carrito + historial del chat)."""

    phone: str
    greeted: bool = False
    cart: dict[int, int] = field(default_factory=dict)  # item_id -> cantidad
    history: list[dict] = field(default_factory=list)  # mensajes para el LLM


@dataclass(frozen=True)
class Order:
    id: int
    phone: str
    items: dict[int, int]
    total: float
