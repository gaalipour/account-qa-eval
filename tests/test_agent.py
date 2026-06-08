"""Tests for the baseline agent, exercised entirely offline via the stub.

No mocking or monkeypatching: we inject a StubLLMClient and parameterize the
data it returns (and inspect the prompt it received).
"""

from __future__ import annotations

from collections.abc import Sequence

from accountqa.agent import NaiveAccountAgent
from accountqa.data import load_account
from accountqa.llm import ChatMessage, StubLLMClient


def test_agent_returns_stub_answer() -> None:
    llm = StubLLMClient(responses=["a placeholder answer"])
    agent = NaiveAccountAgent(llm)

    result = agent.answer(load_account("acme"), "What plan are they on?")

    assert result.answer == "a placeholder answer"
    assert result.model == "stub-llm"
    assert result.prompt_chars > 0


def test_baseline_dumps_entire_account_into_prompt() -> None:
    """The baseline's defining (weak) behavior: the whole account is in context."""
    captured: list[Sequence[ChatMessage]] = []

    def responder(messages: Sequence[ChatMessage]) -> str:
        captured.append(messages)
        return "ok"

    llm = StubLLMClient(responder=responder)
    NaiveAccountAgent(llm).answer(load_account("globex"), "How much MRR?")

    system_content = captured[0][0].content
    # Both the live and the canceled line items are dumped verbatim - which is
    # exactly the kind of thing that makes the naive baseline easy to fool.
    assert "Platform Business" in system_content
    assert "Premium Support" in system_content


def test_question_is_passed_as_user_message() -> None:
    llm = StubLLMClient(default="ok")
    messages = NaiveAccountAgent(llm).build_messages(load_account("initech"), "Who is the buyer?")

    assert messages[0].role == "system"
    assert messages[-1].role == "user"
    assert messages[-1].content == "Who is the buyer?"
