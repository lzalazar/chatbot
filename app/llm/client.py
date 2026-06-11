"""Puerto hacia el LLM (DIP): los handlers dependen de este protocolo,
no del SDK de un proveedor. Cambiar de proveedor = nueva implementación.
"""

from dataclasses import dataclass, field
from typing import Protocol


@dataclass(frozen=True)
class ToolCall:
    id: str
    name: str
    arguments: dict


@dataclass(frozen=True)
class LLMReply:
    text: str | None
    tool_calls: list[ToolCall] = field(default_factory=list)


class LLMClient(Protocol):
    def chat(self, messages: list[dict], tools: list[dict]) -> LLMReply:
        """Envía la conversación (formato OpenAI-compatible) y devuelve la respuesta."""
        ...
