"""Handler conversacional con LLM + tool calling.

El LLM interpreta lenguaje natural, pero el estado del pedido lo administra
OrderService a través de tools: el modelo nunca calcula precios ni totales.
"""

import json

from app.domain.exceptions import DomainError
from app.domain.repository import SessionRepository
from app.handlers.presenter import render_menu
from app.llm.client import LLMClient, LLMReply
from app.services.order_service import OrderService

MAX_TOOL_ROUNDS = 5


class OrderTools:
    """Tools que el LLM puede invocar. Cada una delega en OrderService."""

    def __init__(self, service: OrderService):
        self._service = service

    def schemas(self) -> list[dict]:
        return [
            _tool(
                "agregar_producto",
                "Agrega un producto al pedido del cliente.",
                {
                    "item_id": {"type": "integer", "description": "Número del producto en el menú"},
                    "cantidad": {"type": "integer", "description": "Cantidad a agregar (default 1)"},
                },
                required=["item_id"],
            ),
            _tool("ver_pedido", "Devuelve el contenido actual del pedido y su total.", {}),
            _tool(
                "confirmar_pedido",
                "Confirma y cierra el pedido. Usar solo cuando el cliente confirmó explícitamente.",
                {},
            ),
            _tool("cancelar_pedido", "Vacía el carrito del cliente.", {}),
        ]

    def execute(self, name: str, phone: str, args: dict) -> str:
        try:
            if name == "agregar_producto":
                item = self._service.add_item(phone, args["item_id"], args.get("cantidad", 1))
                return f"OK, agregado {item.name} x{args.get('cantidad', 1)}. {self._cart_text(phone)}"
            if name == "ver_pedido":
                return self._cart_text(phone)
            if name == "confirmar_pedido":
                order = self._service.confirm(phone)
                return f"Pedido #{order.id} confirmado. Total: ${order.total:,.0f}"
            if name == "cancelar_pedido":
                self._service.cancel(phone)
                return "Carrito vaciado."
            return f"Error: tool desconocida '{name}'"
        except DomainError as exc:
            return f"Error: {exc}"

    def _cart_text(self, phone: str) -> str:
        items = self._service.cart_items(phone)
        if not items:
            return "El carrito está vacío."
        detail = ", ".join(f"{item.name} x{qty}" for item, qty in items)
        return f"Carrito: {detail}. Total: ${self._service.cart_total(phone):,.0f}"


class LLMHandler:
    def __init__(self, client: LLMClient, service: OrderService, sessions: SessionRepository):
        self._client = client
        self._tools = OrderTools(service)
        self._sessions = sessions
        self._system_prompt = self._build_system_prompt(service)

    def handle(self, phone: str, text: str) -> str:
        session = self._sessions.get_session(phone)
        if not session.history:
            session.history.append({"role": "system", "content": self._system_prompt})
        session.history.append({"role": "user", "content": text})

        for _ in range(MAX_TOOL_ROUNDS):
            reply = self._client.chat(session.history, self._tools.schemas())
            if not reply.tool_calls:
                final = reply.text or ""
                session.history.append({"role": "assistant", "content": final})
                return final

            session.history.append(_assistant_message(reply))
            for call in reply.tool_calls:
                result = self._tools.execute(call.name, phone, call.arguments)
                session.history.append(
                    {"role": "tool", "tool_call_id": call.id, "content": result}
                )

        return "Perdón, me trabé procesando tu pedido 😅 ¿Me lo repetís?"

    @staticmethod
    def _build_system_prompt(service: OrderService) -> str:
        return (
            "Sos el asistente de pedidos de un local de comida, atendiendo por WhatsApp.\n\n"
            + render_menu(service.list_menu())
            + "\n\nReglas:\n"
            "- Tomá el pedido usando las tools; nunca inventes productos ni precios.\n"
            "- Si piden algo fuera del menú, ofrecé alternativas del menú.\n"
            "- Antes de confirmar, repetí el pedido con el total y pedí confirmación explícita.\n"
            "- Respondé corto y amable: es WhatsApp, nada de párrafos largos."
        )


def _tool(name: str, description: str, properties: dict, required: list[str] | None = None) -> dict:
    return {
        "type": "function",
        "function": {
            "name": name,
            "description": description,
            "parameters": {
                "type": "object",
                "properties": properties,
                "required": required or [],
            },
        },
    }


def _assistant_message(reply: LLMReply) -> dict:
    return {
        "role": "assistant",
        "content": reply.text,
        "tool_calls": [
            {
                "id": call.id,
                "type": "function",
                "function": {"name": call.name, "arguments": json.dumps(call.arguments)},
            }
            for call in reply.tool_calls
        ],
    }
