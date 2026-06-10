"""Run the baseline eval.

Usage:
    python -m eval.run_baseline --provider stub --runs 1
    python -m eval.run_baseline --provider openai --runs 3
    python -m eval.run_baseline --provider openai --runs 3 --reference-date 2026-06-10
"""
from __future__ import annotations

import argparse
import json
import logging
import os
from datetime import date, datetime
from pathlib import Path

from accountqa.agent import NaiveAccountAgent
from accountqa.llm import StubLLMClient
from accountqa.openai_client import OpenAIClient
from eval.cases import CASES
from eval.reporter import print_report
from eval.runner import run_eval


from typing import Optional

def build_llm(provider: str, model: Optional[str] = None):
    if provider == "stub":
        return StubLLMClient(default="I don't have enough information to answer that.")
    return OpenAIClient(model=model or "gpt-4o-mini")


def main():
    parser = argparse.ArgumentParser(description="Run baseline eval")
    parser.add_argument("--provider", default="openai", choices=["openai", "stub"])
    parser.add_argument("--model", default=None, help="Model for the agent (default: gpt-4o-mini)")
    parser.add_argument("--judge-model", default="gpt-5.4-mini-2026-03-17", help="Model for LLM judge")
    parser.add_argument("--runs", type=int, default=3)
    parser.add_argument("--reference-date", type=str, default=None, help="YYYY-MM-DD reference date")
    parser.add_argument("--output", type=str, default=None, help="Save report JSON to this path")
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", datefmt="%H:%M:%S")

    ref_date = date.fromisoformat(args.reference_date) if args.reference_date else None

    llm = build_llm(args.provider, args.model)
    agent = NaiveAccountAgent(llm)

    judge_llm = None
    if args.provider != "stub":
        judge_llm = OpenAIClient(model=args.judge_model)

    report = run_eval(
        agent=agent,
        cases=CASES,
        judge_llm=judge_llm,
        runs_per_case=args.runs,
        reference_date=ref_date,
    )

    print_report(report)

    results_dir = Path("eval/results")
    results_dir.mkdir(parents=True, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_path = args.output or str(results_dir / f"{agent.name}_{args.provider}_{ts}.json")
    with open(out_path, "w") as f:
        json.dump(report.model_dump(), f, indent=2)
    print(f"Report saved to {out_path}")


if __name__ == "__main__":
    main()
