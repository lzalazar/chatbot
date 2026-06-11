"""Decorator de resiliencia: si el handler primario falla, responde el secundario."""

import logging

from app.handlers.base import MessageHandler

logger = logging.getLogger(__name__)


class FallbackHandler:
    def __init__(self, primary: MessageHandler, fallback: MessageHandler):
        self._primary = primary
        self._fallback = fallback

    def handle(self, phone: str, text: str) -> str:
        try:
            return self._primary.handle(phone, text)
        except Exception:
            logger.exception("El handler primario falló; usando fallback")
            return self._fallback.handle(phone, text)
