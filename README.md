# Account Q&A - Evaluation Exercise

You have an agent that answers natural-language questions about a single B2B
customer account (the kind of question a customer-success manager or account
executive asks while prepping for a call). The agent works, but it is
**deliberately naive**. Your job is to make it meaningfully better - and to
prove that it got better.

## What we're looking for

This is an evaluation-driven exercise. The headline skill we care about is
**building a useful evaluation loop** for this account Q&A task, and then
**using that loop to drive a real, measured improvement** to the agent.

Concretely, by the end you should have:

1. **An evaluation loop you built.** Decide what a "test case" is, what the
   expected output / behavior is, and how you grade the agent's answers.
   Deterministic checks, an LLM judge, or a mix - your call. There is no
   grader or ground truth provided; designing it is the point.
2. **A baseline measurement** of the naive agent through that loop.
3. **At least one measured improvement** to the agent (or to how it uses the
   data), with a clear before/after story from your own eval.

The evaluation is the centerpiece; the measured improvement is what proves your
eval was pointed at something real. We are far more interested in *how you
decide what "good" means and how you measure it* than in any particular score.

You are encouraged to use AI coding tools. We don't care how you get there; we
care that you can explain and defend what you built.

## Time

This is part of a ~2-hour session. Expect roughly an hour of focused solo
build time, framed by discussion before and a walkthrough after. You are not
expected to ship a polished system - we want to see the direction of your
thinking and a working loop, not a finished product.

## What's in the box

```
accountqa/
  schema.py          Strongly-typed (Pydantic) account schema - the data contract.
  data.py            Loads + validates accounts from data/accounts/*.json.
  llm.py             LLMClient protocol + a deterministic offline StubLLMClient.
  openai_client.py   Real LLMClient backed by an OpenAI-compatible API.
  agent.py           NaiveAccountAgent - the baseline you will beat.
  cli.py             Run the agent against one account + question.
data/
  accounts/*.json    Six mock accounts (validated against schema.py).
  SCHEMA.md          Human-readable tour of the schema and the dataset.
examples/
  questions.md       A grab-bag of example questions to get you oriented.
  run_baseline.py    Tiny demo: loop some questions through the agent.
tests/               Tests for the loader and the baseline agent (offline).
```

The agent depends only on the `LLMClient` *protocol*, so you can develop and
test entirely offline with the stub, then switch to a real model when you want.

## Setup

Python 3.11+.

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"     # runtime deps + `accountqa` on the path + pytest
# (or just: make setup)
# (or: pip install -r requirements.txt, then prefix commands with PYTHONPATH=.)
```

There's a `Makefile` with shortcuts: `make setup`, `make test`, `make list`,
`make demo`, and `make ask ACCOUNT=hooli Q="How many open tickets?"`.

To use a real model, set an API key (offline stub runs need nothing). Any
capable chat model is fine; the default (`gpt-4o-mini`) works well.

```bash
export OPENAI_API_KEY=sk-...
# optional, for an OpenAI-compatible proxy:
# export OPENAI_BASE_URL=...
```

## Run it

List accounts:

```bash
python -m accountqa.cli --list
```

Ask a question offline (deterministic stub - returns a placeholder, but proves
the wiring works):

```bash
python -m accountqa.cli --account globex \
  --question "What is their current monthly recurring revenue?" --provider stub
```

Ask a real model:

```bash
python -m accountqa.cli --account globex \
  --question "What is their current monthly recurring revenue?" --provider openai
```

Call it programmatically (this is how you'll drive your eval):

```python
from accountqa.agent import NaiveAccountAgent
from accountqa.data import load_account
from accountqa.openai_client import OpenAIClient

agent = NaiveAccountAgent(OpenAIClient())
result = agent.answer(load_account("globex"), "How many open tickets are there?")
print(result.answer)
```

Run the included tests:

```bash
pytest
```

## How the baseline works (and why it's weak)

`NaiveAccountAgent` serializes the **entire** account to JSON, drops it into the
system prompt, and asks the model the question. That's it. It is intentionally
naive and obviously improvable - but we're not going to tell you how it breaks.
Let your evaluation tell you where it actually fails, and use that to decide
what to change.

## Decisions you'll need to make

These are intentionally left open. Pick a reasonable answer and make it explicit
- your reasoning is part of what we review:

- **There is no notion of "today" in the data.** Several questions (overdue?
  days to renewal?) are undefined without one. Pick a reference date, document
  it, and feed it to your agent/eval however you see fit.
- **"Current MRR" is ambiguous.** It could mean the stored `mrr` field (revenue
  of record) or the sum of *active* subscription line items - and on some
  accounts these genuinely differ (a line can be `paused` but still on contract,
  or `canceled`). A naive sum of *every* line item overstates it. Decide what
  you count and grade against.
- **"Open" is overloaded.** A ticket `status` of `open` vs `pending`, an invoice
  `status` of `open`, and an "open" opportunity (any `stage` other than
  `closed_won`/`closed_lost` - i.e. including `discovery`/`proposal`/
  `negotiation`) are three different things. For "open tickets" specifically,
  whether you include `pending` is your call - just state which you mean.
- **Currency can vary.** Some invoices are denominated differently from the
  account's `mrr`/`arr` (e.g. EUR vs USD). This is intentional, not a data bug;
  don't blindly sum or compare across currencies.

## Ground rules / notes

- You may add files, dependencies, scripts, dashboards - whatever helps.
- You may change the agent however you like, including how it uses the data.
- Keep `schema.py` and the JSON data as the source of truth; if you derive or
  precompute things, derive them *from* this data.
- When a question's answer isn't in the data, the *right* behavior is usually to
  say so rather than guess - but how you handle that is up to you.
- A reasonable scope is on the order of 10-20 cases; we care about the loop and
  the reasoning, not volume.
- "Better" means a measurable lift on the cases you write (and ideally fewer
  obvious failures) - there's no target number to hit.
- Model answers are free text: the same fact shows up in many forms (a number as
  digits or words, different date formats, a partial refusal). Decide how robust
  your grading needs to be so you're measuring the agent, not your string
  matching.
- Model answers can vary run-to-run even at temperature 0, so a single run is a
  shaky measurement - consider running each case a few times (e.g. 3) and
  reporting how it does across runs.
- If you add your own package (e.g. an `eval/` module), run it with
  `python -m eval.your_script`; like `accountqa`, it needs no `__init__.py`.

Good luck - show us how you think.
