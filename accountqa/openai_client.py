"""Real :class:`~accountqa.llm.LLMClient` backed by the OpenAI API.

Isolated in its own module so offline code paths (the stub client, the data
loader, tests) never import ``openai`` or require an API key. An API key is
only needed to *construct* this client, not to import it.

Reads ``OPENAI_API_KEY`` and optional ``OPENAI_BASE_URL`` from the environment.
"""

from __future__ import annotations

import os
from collections.abc import Sequence
from typing import cast

from openai import OpenAI
from openai.types.chat import ChatCompletionMessageParam

from accountqa.llm import ChatMessage

DEFAULT_MODEL = "gpt-4o-mini"


class OpenAIClient:
    """Chat-completion client for an OpenAI-compatible endpoint."""

    def __init__(
        self,
        *,
        model: str = DEFAULT_MODEL,
        api_key: str | None = None,
        base_url: str | None = None,
    ) -> None:
        key = api_key if api_key is not None else os.environ.get("OPENAI_API_KEY")
        if not key:
            raise RuntimeError(
                "OPENAI_API_KEY is not set. Export it, pass api_key=..., or use "
                "the stub provider (--provider stub) for offline runs."
            )
        resolved_base_url = base_url if base_url is not None else os.environ.get("OPENAI_BASE_URL")
        self._client = OpenAI(api_key=key, base_url=resolved_base_url or None)
        self._model = model

    @property
    def model(self) -> str:
        return self._model

    def complete(self, messages: Sequence[ChatMessage], *, temperature: float = 0.0) -> str:
        payload: list[ChatCompletionMessageParam] = [
            cast(ChatCompletionMessageParam, {"role": m.role, "content": m.content})
            for m in messages
        ]
        completion = self._client.chat.completions.create(
            model=self._model,
            temperature=temperature,
            messages=payload,
        )
        content = completion.choices[0].message.content
        return content if content is not None else ""
