from __future__ import annotations

import logging
import time
from collections import defaultdict
from datetime import date
from typing import Dict, List, Optional

log = logging.getLogger(__name__)

from accountqa.data import load_account
from accountqa.llm import LLMClient
from eval.graders import grade
from eval.models import CaseResult, EvalCase, EvalReport


def run_eval(
    agent,
    cases: List[EvalCase],
    judge_llm: Optional[LLMClient] = None,
    runs_per_case: int = 3,
    reference_date: Optional[date] = None,
) -> EvalReport:
    if reference_date is None:
        reference_date = date.today()

    accounts: Dict = {}
    results: List[CaseResult] = []
    total_calls = len(cases) * runs_per_case
    call_num = 0

    log.info("Starting eval: %d cases × %d runs = %d calls", len(cases), runs_per_case, total_calls)

    for case in cases:
        if case.account_id not in accounts:
            accounts[case.account_id] = load_account(case.account_id)
        account = accounts[case.account_id]

        question = case.question
        ref = case.reference_date or reference_date
        if case.reference_date is not None:
            question = f"Today's date is {ref.isoformat()}. {question}"

        for run_idx in range(runs_per_case):
            call_num += 1
            log.info("[%d/%d] Case %s run %d — %s", call_num, total_calls, case.id, run_idx + 1, case.account_id)

            t0 = time.perf_counter()
            result = agent.answer(account, question)
            elapsed_ms = (time.perf_counter() - t0) * 1000

            score, explanation, matched = grade(case, result.answer, judge_llm)
            log.info("  → score=%.0f%% (%.1fs) %s", score * 100, elapsed_ms / 1000, explanation[:60])

            results.append(CaseResult(
                case_id=case.id,
                account_id=case.account_id,
                question=question,
                category=case.category.value,
                grade_method=case.grade_method.value,
                pitfall=case.pitfall,
                acceptable_answers=case.acceptable_answers,
                rubric=case.rubric,
                run_index=run_idx,
                answer=result.answer,
                grade=score,
                matched_answer=matched,
                grade_explanation=explanation,
                prompt_chars=result.prompt_chars,
                latency_ms=elapsed_ms,
            ))

    # Aggregate
    case_scores: Dict[str, List[float]] = defaultdict(list)
    cat_scores: Dict[str, List[float]] = defaultdict(list)
    case_to_cat = {c.id: c.category.value for c in cases}
    case_weights = {c.id: c.weight for c in cases}

    for r in results:
        case_scores[r.case_id].append(r.grade)

    weighted_sum = 0.0
    weight_total = 0.0
    for case_id, scores in case_scores.items():
        avg = sum(scores) / len(scores)
        w = case_weights[case_id]
        weighted_sum += avg * w
        weight_total += w
        cat_scores[case_to_cat[case_id]].append(avg)

    by_category = {
        cat: sum(scores) / len(scores) for cat, scores in cat_scores.items()
    }
    overall = weighted_sum / weight_total if weight_total else 0.0

    return EvalReport(
        agent_name=agent.name,
        model=agent._llm.model,
        total_cases=len(cases),
        runs_per_case=runs_per_case,
        overall_score=round(overall, 3),
        by_category={k: round(v, 3) for k, v in by_category.items()},
        results=results,
    )
