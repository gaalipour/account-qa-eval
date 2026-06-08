"""Tiny demo: loop a few questions through the baseline agent and print answers.

This is a *usage* example, not an evaluation - there is no grading here. It
exists so you can see how to drive the agent programmatically before you build
your own eval loop on top of it.

Run offline (placeholder answers, no key needed):

    python examples/run_baseline.py

Run against a real model:

    OPENAI_API_KEY=sk-... python examples/run_baseline.py --provider openai
"""

from __future__ import annotations

import argparse

from accountqa.agent import NaiveAccountAgent
from accountqa.data import load_account
from accountqa.llm import LLMClient, StubLLMClient
from accountqa.openai_client import OpenAIClient

DEMO = [
    ("acme", "What plan tier is this account on?"),
    ("globex", "What is their current monthly recurring revenue?"),
    ("umbrella", "How many open support tickets are there right now?"),
    ("initech", "Who is the economic buyer on this account?"),
    ("vandelay", "What is the single biggest blocker to their renewal?"),
]


def build_llm(provider: str) -> LLMClient:
    if provider == "openai":
        return OpenAIClient()
    return StubLLMClient(default="[stub] use --provider openai for a real answer")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--provider", choices=("stub", "openai"), default="stub")
    args = parser.parse_args()

    agent = NaiveAccountAgent(build_llm(args.provider))
    for account_id, question in DEMO:
        account = load_account(account_id)
        result = agent.answer(account, question)
        print(f"\n[{account_id}] Q: {question}")
        print(f"A: {result.answer}")


if __name__ == "__main__":
    main()
