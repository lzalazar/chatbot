"""Handler basado en comandos (sin LLM). Sirve de fallback y para tests/demo."""

import re

from app.domain.exceptions import EmptyCartError, InvalidQuantityError, ItemNotFoundError
from app.domain.repository import SessionRepository
from app.handlers.presenter import AYUDA, render_cart, render_menu
from app.services.order_service import OrderService

CANTIDAD_RE = re.compile(r"^\s*(\d+)\s*(?:x\s*(\d+))?\s*$", re.IGNORECASE)


class CommandHandler:
    def __init__(self, service: OrderService, sessions: SessionRepository):
        self._service = service
        self._sessions = sessions

    def handle(self, phone: str, text: str) -> str:
        session = self._sessions.get_session(phone)
        text = text.strip().lower()

        if not session.greeted:
            session.greeted = True
            return (
                "¡Hola! 👋 Soy el bot de pedidos.\n\n"
                + render_menu(self._service.list_menu())
                + "\n\n"
                + AYUDA
            )

        if text in ("menu", "menú"):
            return render_menu(self._service.list_menu())

        if text in ("ver", "pedido", "carrito"):
            return self._render_cart(phone)

        if text == "cancelar":
            self._service.cancel(phone)
            return "Listo, vacié tu pedido. Escribí *menu* cuando quieras arrancar de nuevo."

        if text == "confirmar":
            return self._confirm(phone)

        match = CANTIDAD_RE.match(text)
        if match:
            return self._add_item(phone, int(match.group(1)), int(match.group(2) or 1))

        return "No te entendí 🤔\n\n" + AYUDA

    def _render_cart(self, phone: str) -> str:
        return render_cart(self._service.cart_items(phone), self._service.cart_total(phone))

    def _confirm(self, phone: str) -> str:
        try:
            order = self._service.confirm(phone)
        except EmptyCartError:
            return "Todavía no agregaste nada. Escribí *menu* para ver las opciones."
        return (
            f"✅ ¡Pedido *#{order.id}* confirmado!\n"
            f"Total: *${order.total:,.0f}*\n"
            "Te avisamos cuando esté listo. ¡Gracias!"
        )

    def _add_item(self, phone: str, item_id: int, qty: int) -> str:
        try:
            item = self._service.add_item(phone, item_id, qty)
        except ItemNotFoundError:
            return f"No tengo el producto {item_id} en el menú. Escribí *menu* para ver las opciones."
        except InvalidQuantityError:
            return "La cantidad tiene que ser al menos 1."
        return f"Agregué *{item.name} x{qty}*. 👍\n\n" + self._render_cart(phone)
