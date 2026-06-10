from __future__ import annotations

from datetime import date
from enum import Enum
from typing import Dict, List, Optional

from pydantic import BaseModel, Field


class QuestionCategory(str, Enum):
    FACTUAL = "factual"
    COUNTING = "counting"
    AGGREGATION = "aggregation"
    JUDGMENT = "judgment"
    NOT_IN_DATA = "not_in_data"
    TEMPORAL = "temporal"


class GradeMethod(str, Enum):
    EXACT = "exact"
    NUMERIC = "numeric"
    ONE_OF = "one_of"
    CONTAINS_ALL = "contains_all"
    LLM_JUDGE = "llm_judge"
    NONE_EXPECTED = "none"


class AcceptableAnswer(BaseModel):
    value: str
    numeric_value: Optional[float] = None
    tolerance: float = 0.0
    rationale: str = ""


class EvalCase(BaseModel):
    id: str
    account_id: str
    question: str
    category: QuestionCategory
    grade_method: GradeMethod
    acceptable_answers: List[AcceptableAnswer]
    rubric: Optional[str] = None
    reference_date: Optional[date] = None
    pitfall: str = ""
    weight: float = 1.0


class CaseResult(BaseModel):
    case_id: str
    account_id: str = ""
    question: str = ""
    category: str = ""
    grade_method: str = ""
    pitfall: str = ""
    acceptable_answers: List[AcceptableAnswer] = Field(default_factory=list)
    rubric: Optional[str] = None
    run_index: int
    answer: str
    grade: float = Field(ge=0.0, le=1.0)
    matched_answer: Optional[str] = None
    grade_explanation: str = ""
    prompt_chars: int = 0
    latency_ms: float = 0.0


class EvalReport(BaseModel):
    agent_name: str
    model: str
    total_cases: int
    runs_per_case: int
    overall_score: float
    by_category: Dict[str, float]
    results: List[CaseResult]
