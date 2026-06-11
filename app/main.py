"""API del chatbot de pedidos por WhatsApp."""

from fastapi import FastAPI
from pydantic import BaseModel

from app.factory import build_handler
from app.handlers.base import MessageHandler
from app.infrastructure.memory import InMemoryStore

app = FastAPI(title="Chatbot de pedidos por WhatsApp", version="0.2.0")

store = InMemoryStore()
_handler: MessageHandler | None = None


def get_handler() -> MessageHandler:
    global _handler
    if _handler is None:
        _handler = build_handler(store)
    return _handler


class IncomingMessage(BaseModel):
    phone: str
    message: str


class BotReply(BaseModel):
    reply: str


@app.post("/webhook", response_model=BotReply)
def webhook(incoming: IncomingMessage) -> BotReply:
    """Recibe un mensaje entrante (desde el puente de WhatsApp) y devuelve la respuesta."""
    return BotReply(reply=get_handler().handle(incoming.phone, incoming.message))


@app.get("/menu")
def get_menu():
    return store.list_items()


@app.get("/orders")
def get_orders():
    """Pedidos confirmados (en memoria)."""
    return store.list_orders()


@app.get("/health")
def health():
    return {"status": "ok"}
