# Account data schema

The authoritative definition lives in [`accountqa/schema.py`](../accountqa/schema.py).
Every file in `data/accounts/*.json` is validated against it at load time
(unknown fields are rejected), so the code and the data cannot silently drift.

## Top-level: `Account`

One JSON file = one account = the full unit of work the agent reasons about.

| Field | Type | Notes |
|---|---|---|
| `id` | str | Stable identifier (also the filename stem). |
| `name`, `industry`, `region`, `website`, `employee_count` | — | Firmographics. |
| `plan_tier` | enum | `free \| starter \| pro \| business \| enterprise` |
| `status` | enum | `trial \| active \| suspended \| churned` |
| `health_score` | int 0-100 | 0 critical ... 100 healthy. |
| `seats_purchased`, `seats_active` | int | Entitlement vs. actual usage. |
| `mrr`, `arr` | float | Monthly / annual recurring revenue **of record**. |
| `csm_owner`, `account_exec` | str | Internal owners. |
| `created_at`, `contract_start`, `contract_end`, `renewal_date` | date | |
| `contacts` | list[Contact] | |
| `subscriptions` | list[Subscription] | Billed line items. |
| `usage` | list[UsageMonth] | Monthly telemetry, oldest -> newest. |
| `tickets` | list[SupportTicket] | |
| `invoices` | list[Invoice] | |
| `opportunities` | list[Opportunity] | Sales pipeline. |
| `activities` | list[Activity] | Timeline of touchpoints. |

## Nested entities

- **Contact** — `id, name, title, email, role, is_primary, last_active_at`.
  `role ∈ {economic_buyer, decision_maker, champion, end_user, blocker}`.
- **Subscription** — `id, product, quantity, unit_price_monthly, status, start_date,
  end_date`. `status ∈ {active, canceled, paused}`.
- **UsageMonth** — `month (YYYY-MM), active_users, api_calls, seats_used`.
- **SupportTicket** — `id, subject, category, severity, status, opened_at,
  resolved_at, contact_id, csat`. `status ∈ {open, pending, resolved, closed}`,
  `severity ∈ {low, medium, high, urgent}`.
- **Invoice** — `id, number, amount, currency, issued_at, due_at, paid_at, status`.
  `status ∈ {draft, open, paid, overdue, void}`.
- **Opportunity** — `id, name, type, stage, amount, currency, probability,
  created_at, close_date, owner`. `stage ∈ {discovery, proposal, negotiation,
  closed_won, closed_lost}`; `currency` defaults to USD.
- **Activity** — `id, type, timestamp, summary, author, contact_id`.
  `type ∈ {call, email, meeting, qbr, note, support}`.

## The dataset

Six accounts ship in `data/accounts/`. They span healthy -> distressed and mix
clean lookups with cases that require real work:

| id | shape | scale |
|---|---|---|
| `acme` | Healthy enterprise | small/medium |
| `globex` | At-risk business | small/medium |
| `initech` | Small starter | small |
| `umbrella` | Distressed pro | medium |
| `vandelay` | Large enterprise | large (8 contacts, 10 tickets, 12 activities) |
| `hooli` | Large enterprise | extra-large (12 contacts, 30 tickets, mixed-currency invoices/opps) |

## Modeling notes (decisions left to you)

- **No "today".** Nothing in the data encodes the current date; relative-time
  questions are undefined until you pick and document a reference date.
- **Two plausible MRRs.** The stored `mrr` field (revenue of record) vs. the sum
  of *active* `subscriptions` line items genuinely differ on some accounts - a
  line may be `paused` (still on contract, not billing) or `canceled`. A naive
  sum of every line item overstates it. Decide which you treat as "current MRR".
- **"Open" is overloaded** across ticket status, invoice status, and
  not-yet-closed opportunities.
- **Currency varies.** Some accounts' invoices are in EUR while `mrr`/`arr` are
  in USD. Intentional - don't assume an FX rate. (`Opportunity.amount` has no
  currency field; treat it as USD ACV.)

> No expected answers ship with this dataset. Establishing ground truth is part
> of the exercise.
