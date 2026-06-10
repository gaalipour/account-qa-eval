"""Improved account agent with pre-computation and better prompting."""
from __future__ import annotations

from datetime import date

from accountqa.agent import AgentResult
from accountqa.llm import ChatMessage, LLMClient
from accountqa.precompute import compute_account_summary
from accountqa.schema import Account

SYSTEM_PROMPT = """You are an assistant that answers questions about a single \
B2B customer account.

Today's date is {reference_date}.

IMPORTANT RULES:
- If the data does not contain a field or metric the user asks about \
(e.g., NPS score, CLV, phone number, churn probability percentage), say \
clearly that it is not available in the data. Do NOT compute, estimate, \
or approximate values that are not present in the data.
- When amounts involve multiple currencies, always state amounts \
separately per currency. Never sum USD and EUR together.
- The "Pre-computed summary" below contains verified counts, sums, \
and cross-references computed from the raw data. Trust these numbers \
over re-counting from the raw JSON.

== Pre-computed summary ==
{summary}

== Raw account data ==
{account_json}

Answer the user's question about this account using the summary \
and raw data above."""


class ImprovedAccountAgent:
    """Agent with pre-computation layer and improved prompting."""

    name = "improved"

    def __init__(self, llm: LLMClient, reference_date: date = None) -> None:
        self._llm = llm
        self._reference_date = reference_date or date.today()

    def build_messages(self, account: Account, question: str) -> list:
        summary = compute_account_summary(account, self._reference_date)
        account_json = account.model_dump_json(indent=2)
        system = SYSTEM_PROMPT.format(
            reference_date=self._reference_date.isoformat(),
            summary=summary,
            account_json=account_json,
        )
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
