"""Puerto de entrada de mensajes (patrón Strategy)."""

from typing import Protocol


class MessageHandler(Protocol):
    def handle(self, phone: str, text: str) -> str:
        """Procesa un mensaje entrante y devuelve la respuesta para WhatsApp."""
        ...
