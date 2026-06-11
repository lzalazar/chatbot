"""Tests del handler LLM con un cliente fake (sin red) y del fallback."""

from app.handlers.command_handler import CommandHandler
from app.handlers.fallback import FallbackHandler
from app.handlers.llm_handler import LLMHandler
from app.infrastructure.memory import InMemoryStore
from app.llm.client import LLMReply, ToolCall
from app.services.order_service import OrderService

PHONE = "549112233"


class FakeLLMClient:
    """Devuelve respuestas pre-armadas, registrando lo que recibe."""

    def __init__(self, replies: list[LLMReply]):
        self._replies = list(replies)
        self.received: list[list[dict]] = []

    def chat(self, messages, tools):
        self.received.append(list(messages))
        return self._replies.pop(0)


class FailingLLMClient:
    def chat(self, messages, tools):
        raise RuntimeError("API caída")


def build(client):
    store = InMemoryStore()
    service = OrderService(menu=store, sessions=store, orders=store)
    return LLMHandler(client, service, sessions=store), service, store


def test_tool_call_modifica_el_carrito_y_responde():
    fake = FakeLLMClient([
        LLMReply(text=None, tool_calls=[ToolCall("c1", "agregar_producto", {"item_id": 1, "cantidad": 2})]),
        LLMReply(text="¡Listo! Agregué 2 empanadas. ¿Algo más?"),
    ])
    handler, service, _ = build(fake)

    reply = handler.handle(PHONE, "mandame dos empanadas")

    assert reply == "¡Listo! Agregué 2 empanadas. ¿Algo más?"
    assert service.cart_items(PHONE)[0][1] == 2
    # La segunda llamada incluye el resultado de la tool
    assert any(m.get("role") == "tool" for m in fake.received[1])


def test_confirmar_via_tool_crea_pedido():
    fake = FakeLLMClient([
        LLMReply(text=None, tool_calls=[ToolCall("c1", "agregar_producto", {"item_id": 4})]),
        LLMReply(text=None, tool_calls=[ToolCall("c2", "confirmar_pedido", {})]),
        LLMReply(text="Pedido confirmado, ¡gracias!"),
    ])
    handler, _, store = build(fake)

    handler.handle(PHONE, "una gaseosa y confirmá")

    orders = store.list_orders()
    assert len(orders) == 1
    assert orders[0].total == 1500


def test_tool_con_error_de_dominio_no_explota():
    fake = FakeLLMClient([
        LLMReply(text=None, tool_calls=[ToolCall("c1", "agregar_producto", {"item_id": 99})]),
        LLMReply(text="Ese producto no está en el menú."),
    ])
    handler, service, _ = build(fake)

    reply = handler.handle(PHONE, "quiero sushi")

    assert "no está en el menú" in reply
    assert service.cart_items(PHONE) == []
    tool_result = next(m for m in fake.received[1] if m.get("role") == "tool")
    assert tool_result["content"].startswith("Error:")


def test_historial_persiste_entre_mensajes():
    fake = FakeLLMClient([LLMReply(text="¡Hola!"), LLMReply(text="Sí, tenemos pizza.")])
    handler, _, store = build(fake)

    handler.handle(PHONE, "hola")
    handler.handle(PHONE, "¿tienen pizza?")

    history = store.get_session(PHONE).history
    roles = [m["role"] for m in history]
    assert roles == ["system", "user", "assistant", "user", "assistant"]


def test_fallback_usa_command_handler_si_el_llm_falla():
    store = InMemoryStore()
    service = OrderService(menu=store, sessions=store, orders=store)
    llm = LLMHandler(FailingLLMClient(), service, sessions=store)
    command = CommandHandler(service, sessions=store)
    handler = FallbackHandler(primary=llm, fallback=command)

    reply = handler.handle(PHONE, "hola")

    assert "Menú" in reply  # respondió el bot de comandos
