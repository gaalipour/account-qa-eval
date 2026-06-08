"""LLM client abstraction.

The agent depends only on the :class:`LLMClient` protocol, never on a concrete
provider. That keeps it testable offline: tests and demos inject
:class:`StubLLMClient`, which returns data you parameterize it with rather than
calling a network service. The real provider lives in
:mod:`accountqa.openai_client` so importing this module never requires an API
key or the ``openai`` package.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass
from typing import Literal, Protocol, runtime_checkable

Role = Literal["system", "user", "assistant"]


@dataclass(frozen=True)
class ChatMessage:
    role: Role
    content: str


@runtime_checkable
class LLMClient(Protocol):
    """Minimal chat-completion surface the agent relies on."""

    @property
    def model(self) -> str:
        """Identifier of the underlying model, for logging/reporting."""
        ...

    def complete(self, messages: Sequence[ChatMessage], *, temperature: float = 0.0) -> str:
        """Return the assistant's text completion for ``messages``."""
        ...


Responder = Callable[[Sequence[ChatMessage]], str]


class StubLLMClient:
    """Deterministic, offline :class:`LLMClient` for tests and demos.

    Behaviour is parameterized by data, never by patching. Provide either:

    * ``responses`` -- returned in order, one per ``complete`` call; or
    * ``responder`` -- a callable mapping messages to a response (useful for
      asserting on prompt contents, or scripting answers per question).

    If neither is given, every call returns ``default``. Every call's messages
    are recorded on ``calls`` for inspection.
    """

    def __init__(
        self,
        *,
        responses: Sequence[str] | None = None,
        responder: Responder | None = None,
        default: str = "[stub] no response configured",
        model: str = "stub-llm",
    ) -> None:
        self._responses = list(responses) if responses is not None else None
        self._responder = responder
        self._default = default
        self._model = model
        self._cursor = 0
        self.calls: list[list[ChatMessage]] = []

    @property
    def model(self) -> str:
        return self._model

    def complete(self, messages: Sequence[ChatMessage], *, temperature: float = 0.0) -> str:
        self.calls.append(list(messages))
        if self._responder is not None:
            return self._responder(messages)
        if self._responses is not None:
            if self._cursor >= len(self._responses):
                raise AssertionError(
                    f"StubLLMClient ran out of scripted responses after {self._cursor} call(s)."
                )
            response = self._responses[self._cursor]
            self._cursor += 1
            return response
        return self._default
