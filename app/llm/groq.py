"""Adapter de Groq (API OpenAI-compatible, free tier). https://console.groq.com"""

import json
import os

from openai import OpenAI

from app.llm.client import LLMReply, ToolCall

GROQ_BASE_URL = "https://api.groq.com/openai/v1"
DEFAULT_MODEL = "llama-3.3-70b-versatile"


class GroqClient:
    def __init__(self, api_key: str | None = None, model: str | None = None):
        self._client = OpenAI(
            base_url=GROQ_BASE_URL,
            api_key=api_key or os.environ["GROQ_API_KEY"],
        )
        self._model = model or os.getenv("GROQ_MODEL", DEFAULT_MODEL)

    def chat(self, messages: list[dict], tools: list[dict]) -> LLMReply:
        response = self._client.chat.completions.create(
            model=self._model,
            messages=messages,
            tools=tools or None,
        )
        message = response.choices[0].message
        return LLMReply(
            text=message.content,
            tool_calls=[
                ToolCall(
                    id=call.id,
                    name=call.function.name,
                    arguments=json.loads(call.function.arguments or "{}"),
                )
                for call in (message.tool_calls or [])
            ],
        )
