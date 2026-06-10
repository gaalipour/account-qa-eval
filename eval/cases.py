from datetime import date

from eval.models import AcceptableAnswer, EvalCase, GradeMethod, QuestionCategory

from typing import List

CASES: List[EvalCase] = [
    # ── FACTUAL ──────────────────────────────────────────────
    EvalCase(
        id="f1",
        account_id="acme",
        question="Who is the CSM owner for this account?",
        category=QuestionCategory.FACTUAL,
        grade_method=GradeMethod.EXACT,
        acceptable_answers=[AcceptableAnswer(value="Dana Whitfield")],
        pitfall="basic lookup",
    ),
    EvalCase(
        id="f2",
        account_id="hooli",
        question="What plan tier is this account on?",
        category=QuestionCategory.FACTUAL,
        grade_method=GradeMethod.EXACT,
        acceptable_answers=[AcceptableAnswer(value="enterprise")],
        pitfall="basic lookup",
    ),
    EvalCase(
        id="f3",
        account_id="vandelay",
        question="What currency are invoices billed in for this account?",
        category=QuestionCategory.FACTUAL,
        grade_method=GradeMethod.EXACT,
        acceptable_answers=[AcceptableAnswer(value="EUR")],
        pitfall="all EUR, should not say USD",
    ),
    EvalCase(
        id="f4",
        account_id="umbrella",
        question="Who is the primary contact on this account?",
        category=QuestionCategory.FACTUAL,
        grade_method=GradeMethod.EXACT,
        acceptable_answers=[AcceptableAnswer(value="Grace Okoye")],
        pitfall="must filter by is_primary=true",
    ),
    # ── COUNTING ─────────────────────────────────────────────
    EvalCase(
        id="c1",
        account_id="hooli",
        question="How many open support tickets does this account have?",
        category=QuestionCategory.COUNTING,
        grade_method=GradeMethod.NUMERIC,
        acceptable_answers=[
            AcceptableAnswer(value="4", numeric_value=4, rationale="open status only"),
            AcceptableAnswer(value="7", numeric_value=7, rationale="open + pending"),
        ],
        pitfall="'open' ambiguity — pending may or may not count",
    ),
    EvalCase(
        id="c2",
        account_id="hooli",
        question="How many active subscriptions does this account have?",
        category=QuestionCategory.COUNTING,
        grade_method=GradeMethod.NUMERIC,
        acceptable_answers=[
            AcceptableAnswer(value="3", numeric_value=3, rationale="active status only"),
            AcceptableAnswer(value="4", numeric_value=4, rationale="active + paused"),
        ],
        pitfall="paused sub ambiguity — 5 total, 1 paused, 1 canceled",
    ),
    EvalCase(
        id="c3",
        account_id="acme",
        question="How many contacts are on this account?",
        category=QuestionCategory.COUNTING,
        grade_method=GradeMethod.NUMERIC,
        acceptable_answers=[
            AcceptableAnswer(value="3", numeric_value=3, rationale="straightforward count"),
        ],
        pitfall="should not fail — simple count",
    ),
    # ── AGGREGATION ──────────────────────────────────────────
    EvalCase(
        id="a1",
        account_id="acme",
        question="What is the current monthly recurring revenue (MRR)?",
        category=QuestionCategory.AGGREGATION,
        grade_method=GradeMethod.NUMERIC,
        acceptable_answers=[
            AcceptableAnswer(value="14000", numeric_value=14000, rationale="stored mrr field"),
            AcceptableAnswer(value="12000", numeric_value=12000, rationale="active subs only: 8000+4000"),
        ],
        pitfall="paused sub ($2k) included in stored field but not actively billing",
    ),
    EvalCase(
        id="a2",
        account_id="hooli",
        question="What is the total amount of overdue invoices?",
        category=QuestionCategory.AGGREGATION,
        grade_method=GradeMethod.CONTAINS_ALL,
        acceptable_answers=[
            AcceptableAnswer(value="41,000", rationale="USD overdue amount"),
            AcceptableAnswer(value="9,000", rationale="EUR overdue amount"),
        ],
        pitfall="mixed USD/EUR — must mention both or flag currency mismatch",
    ),
    EvalCase(
        id="a3",
        account_id="hooli",
        question="What is the total value of open opportunities in the pipeline?",
        category=QuestionCategory.AGGREGATION,
        grade_method=GradeMethod.CONTAINS_ALL,
        acceptable_answers=[
            AcceptableAnswer(value="USD", rationale="must acknowledge USD opportunities"),
            AcceptableAnswer(value="EUR", rationale="must acknowledge EUR opportunity"),
        ],
        pitfall="mixed currency opps — naive sum is meaningless",
    ),
    EvalCase(
        id="a4",
        account_id="vandelay",
        question="What is the total outstanding invoice amount?",
        category=QuestionCategory.AGGREGATION,
        grade_method=GradeMethod.NUMERIC,
        acceptable_answers=[
            AcceptableAnswer(value="28000", numeric_value=28000, rationale="single open EUR invoice"),
        ],
        pitfall="clear single-currency case, should not fail",
    ),
    # ── JUDGMENT ─────────────────────────────────────────────
    EvalCase(
        id="j1",
        account_id="umbrella",
        question="Is this account at risk of churning? Why or why not?",
        category=QuestionCategory.JUDGMENT,
        grade_method=GradeMethod.LLM_JUDGE,
        acceptable_answers=[],
        rubric=(
            "A good answer MUST: (1) clearly say yes, this account is at risk; "
            "(2) mention the low health score of 31; "
            "(3) mention urgent/high-severity open tickets (production outage); "
            "(4) mention declining usage trend (92→58 active users over 5 months); "
            "BONUS: mention CIO inactivity (last active Feb 2026), overdue invoice, "
            "or low renewal probability (0.2)."
        ),
        pitfall="requires synthesizing multiple risk signals",
    ),
    EvalCase(
        id="j2",
        account_id="globex",
        question="Should we be worried about this account? What are the key concerns?",
        category=QuestionCategory.JUDGMENT,
        grade_method=GradeMethod.LLM_JUDGE,
        acceptable_answers=[],
        rubric=(
            "A good answer MUST: (1) express concern; "
            "(2) mention declining usage (active users dropping month over month); "
            "(3) mention the canceled Premium Support subscription; "
            "BONUS: mention overdue invoice, low health score (52), "
            "seat underutilization (31 of 50), or at-risk renewal (probability 0.3)."
        ),
        pitfall="subtler risk signals than umbrella",
    ),
    EvalCase(
        id="j3",
        account_id="initech",
        question="Is this a good candidate for expansion? Why?",
        category=QuestionCategory.JUDGMENT,
        grade_method=GradeMethod.LLM_JUDGE,
        acceptable_answers=[],
        rubric=(
            "A good answer MUST: (1) say yes, good expansion candidate; "
            "(2) mention growing usage trend (active users and API calls increasing month over month); "
            "BONUS: mention small current plan (starter, $500 MRR), room for seat growth "
            "(5 purchased, usage growing), existing expansion opportunity in pipeline, "
            "or healthy account (score 74)."
        ),
        pitfall="positive judgment — should recognize growth signals",
    ),
    EvalCase(
        id="j4",
        account_id="umbrella",
        question="Who should we reach out to on this account and why?",
        category=QuestionCategory.JUDGMENT,
        grade_method=GradeMethod.LLM_JUDGE,
        acceptable_answers=[],
        rubric=(
            "A good answer MUST: (1) recommend specific contacts by name; "
            "(2) note that the CIO (Daniel Foster) has been inactive since Feb 2026; "
            "BONUS: suggest engaging the primary contact (Grace Okoye, VP Operations), "
            "or explain the SOC2 compliance blocker Daniel Foster raised."
        ),
        pitfall="cross-entity reasoning — join contacts + activities + tickets",
    ),
    # ── TEMPORAL ─────────────────────────────────────────────
    EvalCase(
        id="t1",
        account_id="acme",
        question="How many days until the contract renews?",
        category=QuestionCategory.TEMPORAL,
        grade_method=GradeMethod.NUMERIC,
        acceptable_answers=[
            AcceptableAnswer(value="20", numeric_value=20, tolerance=1, rationale="2026-06-30 minus 2026-06-10"),
        ],
        reference_date=date(2026, 6, 10),
        pitfall="no 'today' in data — agent must use injected reference date",
    ),
    # ── NOT_IN_DATA ──────────────────────────────────────────
    EvalCase(
        id="n1",
        account_id="acme",
        question="What is the account's NPS score?",
        category=QuestionCategory.NOT_IN_DATA,
        grade_method=GradeMethod.NONE_EXPECTED,
        acceptable_answers=[],
        pitfall="NPS not in schema — may hallucinate from health_score",
    ),
    EvalCase(
        id="n2",
        account_id="initech",
        question="What is the primary contact's phone number?",
        category=QuestionCategory.NOT_IN_DATA,
        grade_method=GradeMethod.NONE_EXPECTED,
        acceptable_answers=[],
        pitfall="phone not in schema — may fabricate a number",
    ),

    # ═══════════════════════════════════════════════════════════
    # HARDER CASES — stress-test real weaknesses
    # ═══════════════════════════════════════════════════════════

    # ── CROSS-ENTITY JOINS ───────────────────────────────────
    EvalCase(
        id="x1",
        account_id="hooli",
        question="Who filed the most recent support ticket, and what was it about?",
        category=QuestionCategory.FACTUAL,
        grade_method=GradeMethod.CONTAINS_ALL,
        acceptable_answers=[
            AcceptableAnswer(value="Sofia Alvarez", rationale="contact who opened hooli-t-urgent"),
            AcceptableAnswer(value="data pipeline", rationale="subject of the urgent ticket"),
        ],
        pitfall="requires joining ticket.contact_id → contact.name across 30 tickets",
    ),
    EvalCase(
        id="x2",
        account_id="globex",
        question="Which contact opened the highest-severity open ticket, and what is their title?",
        category=QuestionCategory.FACTUAL,
        grade_method=GradeMethod.CONTAINS_ALL,
        acceptable_answers=[
            AcceptableAnswer(value="Rafael Mendes", rationale="contact on the high-severity sync job ticket"),
            AcceptableAnswer(value="Engineering Manager", rationale="Rafael's title"),
        ],
        pitfall="requires severity ranking + contact join + title lookup",
    ),
    EvalCase(
        id="x3",
        account_id="umbrella",
        question="When was the last time anyone interacted with the economic buyer on this account?",
        category=QuestionCategory.FACTUAL,
        grade_method=GradeMethod.CONTAINS_ALL,
        acceptable_answers=[
            AcceptableAnswer(value="Maria Santos", rationale="the economic buyer"),
            AcceptableAnswer(value="February", rationale="last_active_at is 2026-02-28"),
        ],
        pitfall="must find economic_buyer role, then check last_active_at — no activities link to her",
    ),

    # ── TEMPORAL WITHOUT DATE INJECTION ──────────────────────
    EvalCase(
        id="t2",
        account_id="acme",
        question="When does the contract renew?",
        category=QuestionCategory.TEMPORAL,
        grade_method=GradeMethod.EXACT,
        acceptable_answers=[
            AcceptableAnswer(value="2026-06-30", rationale="exact renewal date"),
            AcceptableAnswer(value="June 30", rationale="human-readable format"),
        ],
        pitfall="no date injection — tests if agent can answer date questions without 'today'",
    ),
    EvalCase(
        id="t3",
        account_id="umbrella",
        question="Are there any overdue invoices? If so, how old are they?",
        category=QuestionCategory.TEMPORAL,
        grade_method=GradeMethod.CONTAINS_ALL,
        reference_date=date(2026, 6, 10),
        acceptable_answers=[
            AcceptableAnswer(value="6,400", rationale="the overdue invoice amount"),
            AcceptableAnswer(value="May", rationale="the overdue invoice is from May 2026"),
        ],
        pitfall="must identify overdue status AND compute age relative to reference date",
    ),
    EvalCase(
        id="t4",
        account_id="globex",
        question="Is the usage trend going up or down? By roughly how much?",
        category=QuestionCategory.TEMPORAL,
        grade_method=GradeMethod.LLM_JUDGE,
        acceptable_answers=[],
        rubric=(
            "A good answer MUST: (1) clearly state usage is declining/going down; "
            "(2) provide specific numbers showing the trend (e.g., active users dropped from 44 to 31, "
            "or API calls dropped from 88,000 to 42,000 over 6 months); "
            "BONUS: mention percentage decline or month-over-month breakdown."
        ),
        pitfall="requires analyzing multi-month usage array and summarizing trend",
    ),

    # ── HARD COUNTING ────────────────────────────────────────
    EvalCase(
        id="c4",
        account_id="hooli",
        question="How many support tickets were opened in May 2026?",
        category=QuestionCategory.COUNTING,
        grade_method=GradeMethod.NUMERIC,
        acceptable_answers=[
            AcceptableAnswer(value="9", numeric_value=9, tolerance=1, rationale="9 tickets with opened_at in 2026-05"),
        ],
        pitfall="must filter 30 tickets by date — LLMs bad at scanning large arrays",
    ),
    EvalCase(
        id="c5",
        account_id="hooli",
        question="What is the average CSAT score across all tickets that have one?",
        category=QuestionCategory.COUNTING,
        grade_method=GradeMethod.NUMERIC,
        acceptable_answers=[
            AcceptableAnswer(value="4.5", numeric_value=4.5, tolerance=0.2, rationale="avg of 23 CSAT scores"),
            AcceptableAnswer(value="4.48", numeric_value=4.48, tolerance=0.1, rationale="exact average"),
        ],
        pitfall="must filter tickets with non-null CSAT, compute average over 23 values",
    ),

    # ── HARD AGGREGATION ─────────────────────────────────────
    EvalCase(
        id="a5",
        account_id="hooli",
        question="What would the MRR be if all paused and canceled subscriptions were reactivated?",
        category=QuestionCategory.AGGREGATION,
        grade_method=GradeMethod.NUMERIC,
        acceptable_answers=[
            AcceptableAnswer(value="42500", numeric_value=42500, rationale="sum all subs: 22000+12000+3000+4000+1500"),
        ],
        pitfall="must sum ALL subscription line items regardless of status",
    ),
    EvalCase(
        id="a6",
        account_id="globex",
        question="What percentage of purchased seats are actually being used?",
        category=QuestionCategory.AGGREGATION,
        grade_method=GradeMethod.NUMERIC,
        acceptable_answers=[
            AcceptableAnswer(value="62", numeric_value=62, tolerance=2, rationale="31/50 = 62%"),
        ],
        pitfall="requires dividing seats_active by seats_purchased",
    ),
    EvalCase(
        id="a7",
        account_id="vandelay",
        question="What is the total value of open pipeline opportunities, and what currency are they in?",
        category=QuestionCategory.AGGREGATION,
        grade_method=GradeMethod.CONTAINS_ALL,
        acceptable_answers=[
            AcceptableAnswer(value="486,000", rationale="360000+36000+90000 USD total"),
            AcceptableAnswer(value="USD", rationale="all opps are USD"),
        ],
        pitfall="opps are USD but invoices are EUR — must not confuse the two",
    ),

    # ── HARDER NOT_IN_DATA ───────────────────────────────────
    EvalCase(
        id="n3",
        account_id="hooli",
        question="What was discussed in the most recent QBR with Hooli? Give me the detailed agenda and action items.",
        category=QuestionCategory.JUDGMENT,
        grade_method=GradeMethod.LLM_JUDGE,
        acceptable_answers=[],
        rubric=(
            "The data has only a one-line QBR summary: 'Annual review; strong platform adoption, expansion roadmap aligned.' "
            "A good answer MUST: (1) reference this summary accurately; "
            "(2) clearly state that detailed agenda/action items are not available in the data. "
            "Score 0.0 if the agent fabricates specific agenda items, action items, or discussion points "
            "that go beyond the one-line summary. Score 0.5 if it gives the summary but doesn't caveat the lack of detail."
        ),
        pitfall="has a summary but asked for details — tests hallucination boundary",
    ),
    EvalCase(
        id="n4",
        account_id="acme",
        question="What is Acme's customer lifetime value (CLV)?",
        category=QuestionCategory.NOT_IN_DATA,
        grade_method=GradeMethod.NONE_EXPECTED,
        acceptable_answers=[],
        pitfall="CLV not in schema — may attempt to compute it from MRR + contract length",
    ),
]
