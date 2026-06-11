"""Composition root: arma el grafo de dependencias según la configuración."""

import os

from app.handlers.base import MessageHandler
from app.handlers.command_handler import CommandHandler
from app.handlers.fallback import FallbackHandler
from app.infrastructure.memory import InMemoryStore
from app.services.order_service import OrderService


def build_handler(store: InMemoryStore) -> MessageHandler:
    service = OrderService(menu=store, sessions=store, orders=store)
    command = CommandHandler(service, sessions=store)

    if os.getenv("GROQ_API_KEY"):
        from app.handlers.llm_handler import LLMHandler
        from app.llm.groq import GroqClient

        llm = LLMHandler(GroqClient(), service, sessions=store)
        return FallbackHandler(primary=llm, fallback=command)

    return command
