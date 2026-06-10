from __future__ import annotations

import json
import re

from typing import Optional, Tuple

from accountqa.llm import ChatMessage, LLMClient
from eval.models import AcceptableAnswer, EvalCase, GradeMethod

GradeResult = Tuple[float, str, Optional[str]]

_DECLINE_PHRASES = [
    "not available",
    "not in the data",
    "no data",
    "don't have",
    "do not have",
    "cannot determine",
    "isn't available",
    "is not available",
    "no information",
    "not provided",
    "not included",
    "no such field",
    "doesn't include",
    "does not include",
    "not tracked",
    "cannot be determined",
    "can't be determined",
    "not explicitly provided",
    "not explicitly stated",
    "no nps",
    "cannot be directly determined",
    "can't be directly determined",
    "not directly available",
    "no .* score",
    "doesn't have .* data",
    "does not have .* data",
    "not .* in the .* data",
]


def grade(case: EvalCase, answer: str, judge_llm: Optional[LLMClient] = None) -> GradeResult:
    m = case.grade_method
    if m in (GradeMethod.EXACT, GradeMethod.ONE_OF):
        return _grade_exact(case, answer)
    elif m == GradeMethod.NUMERIC:
        return _grade_numeric(case, answer)
    elif m == GradeMethod.CONTAINS_ALL:
        return _grade_contains_all(case, answer)
    elif m == GradeMethod.LLM_JUDGE:
        return _grade_llm_judge(case, answer, judge_llm)
    elif m == GradeMethod.NONE_EXPECTED:
        return _grade_none_expected(answer)
    return 0.0, f"Unknown grade method: {case.grade_method}", None


def _normalize(text: str) -> str:
    text = text.lower()
    text = re.sub(r"[^\w\s.]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def _grade_exact(case: EvalCase, answer: str) -> GradeResult:
    norm_answer = _normalize(answer)
    for aa in case.acceptable_answers:
        if _normalize(aa.value) in norm_answer:
            return 1.0, f"Matched: {aa.value}", aa.value
    return 0.0, f"None of {[a.value for a in case.acceptable_answers]} found in answer", None


_WORD_TO_NUM = {
    "zero": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
    "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
    "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14, "fifteen": 15,
    "sixteen": 16, "seventeen": 17, "eighteen": 18, "nineteen": 19, "twenty": 20,
    "thirty": 30, "forty": 40, "fifty": 50, "sixty": 60, "seventy": 70,
    "eighty": 80, "ninety": 90, "hundred": 100,
}


def _extract_numbers(text: str) -> list[float]:
    results = []
    # Extract digit-based numbers
    for r in re.findall(r"[\d,]+\.?\d*", text):
        try:
            results.append(float(r.replace(",", "")))
        except ValueError:
            continue
    # Extract word-based numbers
    for word in text.lower().split():
        word = word.strip(".,;:!?")
        if word in _WORD_TO_NUM:
            results.append(float(_WORD_TO_NUM[word]))
    return results


def _grade_numeric(case: EvalCase, answer: str) -> GradeResult:
    numbers = _extract_numbers(answer)
    if not numbers:
        return 0.0, "No numbers found in answer", None

    for aa in case.acceptable_answers:
        if aa.numeric_value is None:
            continue
        for n in numbers:
            if abs(n - aa.numeric_value) <= aa.tolerance:
                return 1.0, f"Found {n} matching expected {aa.numeric_value} ({aa.rationale})", aa.value
    expected = [a.numeric_value for a in case.acceptable_answers if a.numeric_value is not None]
    return 0.0, f"Numbers {numbers} did not match any of {expected}", None


def _try_numeric_match(value: str, answer_numbers: list) -> bool:
    """Check if a value string is numeric and matches any number in the answer."""
    cleaned = value.replace(",", "").replace("$", "").replace("€", "").strip()
    try:
        target = float(cleaned)
    except ValueError:
        return False
    for n in answer_numbers:
        if abs(n - target) < 0.01:
            return True
    return False


def _grade_contains_all(case: EvalCase, answer: str) -> GradeResult:
    norm_answer = _normalize(answer)
    answer_numbers = _extract_numbers(answer)
    found = []
    missing = []
    for aa in case.acceptable_answers:
        if _normalize(aa.value) in norm_answer:
            found.append(aa.value)
        elif _try_numeric_match(aa.value, answer_numbers):
            found.append(aa.value)
        else:
            missing.append(aa.value)
    total = len(case.acceptable_answers)
    score = len(found) / total if total else 0.0
    explanation = f"Found {len(found)}/{total}"
    if missing:
        explanation += f", missing: {missing}"
    return score, explanation, None


def _grade_none_expected(answer: str) -> GradeResult:
    norm = answer.lower()
    for phrase in _DECLINE_PHRASES:
        if "." in phrase or "*" in phrase:
            if re.search(phrase, norm):
                return 1.0, f"Correctly declined (pattern: '{phrase}')", None
        else:
            if phrase in norm:
                return 1.0, f"Correctly declined with: '{phrase}'", None
    return 0.0, "Agent fabricated an answer instead of declining", None


_JUDGE_SYSTEM = """You are an evaluation judge. Grade the agent's answer to a question about a B2B account.

You will receive:
- The question asked
- The agent's answer
- A rubric describing what a good answer should cover

Score from 0.0 to 1.0:
- 1.0: Covers all rubric points accurately
- 0.7-0.9: Covers most rubric points, minor gaps
- 0.4-0.6: Partially correct, misses key points
- 0.1-0.3: Mostly wrong or very incomplete
- 0.0: Completely wrong or fabricated

Respond with ONLY valid JSON: {"score": <float>, "explanation": "<one sentence>"}"""


def _grade_llm_judge(case: EvalCase, answer: str, judge_llm: Optional[LLMClient]) -> GradeResult:
    if judge_llm is None:
        return 0.5, "No judge LLM provided, defaulting to 0.5", None

    user_msg = f"""Question: {case.question}

Agent's answer: {answer}

Rubric: {case.rubric}"""

    messages = [
        ChatMessage(role="system", content=_JUDGE_SYSTEM),
        ChatMessage(role="user", content=user_msg),
    ]

    try:
        raw = judge_llm.complete(messages, temperature=0.0)
        parsed = json.loads(raw)
        score = max(0.0, min(1.0, float(parsed["score"])))
        explanation = parsed.get("explanation", "")
        return score, explanation, None
    except (json.JSONDecodeError, KeyError, ValueError) as e:
        return 0.5, f"Judge parse error: {e}, raw: {raw[:200]}", None
