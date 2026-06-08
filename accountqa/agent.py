"""The baseline account agent.

This implementation is *intentionally naive*: it serializes the entire account
to JSON, drops that blob into the system prompt, and asks the model to answer
the question. It is functional but obviously improvable -- which is the point.
It is the baseline you are expected to beat.

Finding where it breaks, and proving it with your own evaluation, is part of
the exercise -- so we are deliberately not handing you a list of its flaws.
"""

from __future__ import annotations

from dataclasses import dataclass

from accountqa.llm import ChatMessage, LLMClient
from accountqa.schema import Account

SYSTEM_PROMPT = """You are an assistant that answers questions about a single \
B2B customer account.

Here is the complete account data as JSON:

{account_json}

Answer the user's question about this account."""


@dataclass(frozen=True)
class AgentResult:
    """The artifact a single agent run produces for one question."""

    answer: str
    model: str
    prompt_chars: int


class NaiveAccountAgent:
    """Baseline agent: dump the whole account into the prompt and ask."""

    name = "naive"

    def __init__(self, llm: LLMClient) -> None:
        self._llm = llm

    def build_messages(self, account: Account, question: str) -> list[ChatMessage]:
        account_json = account.model_dump_json(indent=2)
        system = SYSTEM_PROMPT.format(account_json=account_json)
        return [
            ChatMessage(role="system", content=system),
            ChatMessage(role="user", content=question),
        ]

    def answer(self, account: Account, question: str) -> AgentResult:
        messages = self.build_messages(account, question)
        prompt_chars = sum(len(m.content) for m in messages)
        answer = self._llm.complete(messages)
        return AgentResult(
            answer=answer.strip(),
            model=self._llm.model,
            prompt_chars=prompt_chars,
        )
