"""Run the baseline agent against one account + question from the command line.

Examples
--------
Offline (deterministic stub, no API key needed)::

    python -m accountqa.cli --account acme --question "What plan are they on?" \\
        --provider stub

Real model (requires OPENAI_API_KEY)::

    python -m accountqa.cli --account globex \\
        --question "How many open tickets are there?" --provider openai

List the available account ids::

    python -m accountqa.cli --list
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from accountqa.agent import NaiveAccountAgent
from accountqa.data import load_account, load_accounts
from accountqa.llm import LLMClient, StubLLMClient
from accountqa.openai_client import DEFAULT_MODEL, OpenAIClient


def _build_llm(provider: str, model: str | None) -> LLMClient:
    if provider == "stub":
        return StubLLMClient(
            default=(
                "[stub] No real model was called. Re-run with --provider openai "
                "(and OPENAI_API_KEY set) to get a real answer."
            )
        )
    if provider == "openai":
        # A key is only needed to construct OpenAIClient, so stub runs stay offline.
        return OpenAIClient(model=model or DEFAULT_MODEL)
    raise ValueError(f"Unknown provider: {provider}")


def _parse_args(argv: list[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run the baseline account agent.")
    parser.add_argument("--account", help="Account id to query (see --list).")
    parser.add_argument("--question", help="The question to ask about the account.")
    parser.add_argument(
        "--provider",
        choices=("stub", "openai"),
        default="stub",
        help="LLM provider. 'stub' is offline/deterministic. Default: stub.",
    )
    parser.add_argument("--model", default=None, help="Override the model name.")
    parser.add_argument(
        "--data-dir", type=Path, default=None, help="Override the account data directory."
    )
    parser.add_argument(
        "--list", action="store_true", help="List available account ids and exit."
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = _parse_args(argv)

    if args.list:
        for account in load_accounts(args.data_dir).values():
            print(f"{account.id:14s} {account.name}  ({account.plan_tier.value})")
        return 0

    if not args.account or not args.question:
        print("error: --account and --question are required (or use --list).", file=sys.stderr)
        return 2

    account = load_account(args.account, args.data_dir)
    agent = NaiveAccountAgent(_build_llm(args.provider, args.model))
    result = agent.answer(account, args.question)

    print(f"account : {account.name} ({account.id})")
    print(f"model   : {result.model}")
    print(f"prompt  : {result.prompt_chars} chars")
    print("-" * 60)
    print(result.answer)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
