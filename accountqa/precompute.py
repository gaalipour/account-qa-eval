"""Pre-compute structured facts from account data.

Pure Python — no LLM calls. Produces a text summary with verified counts,
sums, cross-entity joins, and temporal calculations that the LLM can
trust instead of re-deriving from raw JSON.
"""
from __future__ import annotations

from collections import defaultdict
from datetime import date, datetime
from typing import Dict, List, Optional

from accountqa.schema import Account, Contact, OpportunityStage


def compute_account_summary(account: Account, reference_date: date) -> str:
    contacts_by_id = {c.id: c for c in account.contacts}
    sections = [
        _contract_summary(account, reference_date),
        _contact_summary(account, reference_date),
        _subscription_summary(account),
        _usage_summary(account),
        _ticket_summary(account, contacts_by_id),
        _invoice_summary(account, reference_date),
        _pipeline_summary(account),
    ]
    return "\n\n".join(s for s in sections if s)


def _resolve_contact(contacts_by_id: Dict[str, Contact], contact_id: Optional[str]) -> str:
    if not contact_id or contact_id not in contacts_by_id:
        return "unknown contact"
    c = contacts_by_id[contact_id]
    return f"{c.name} ({c.title}, {c.role.value})"


def _contract_summary(account: Account, ref: date) -> str:
    days_to_renewal = (account.renewal_date - ref).days
    lines = [
        "CONTRACT:",
        f"  Renewal date: {account.renewal_date} ({days_to_renewal} days from today, {ref})",
        f"  Contract end: {account.contract_end}",
        f"  Contract start: {account.contract_start}",
        f"  Account created: {account.created_at}",
    ]
    return "\n".join(lines)


def _contact_summary(account: Account, ref: date) -> str:
    lines = ["CONTACTS:"]
    for c in account.contacts:
        parts = [f"  {c.name} ({c.title}, {c.role.value})"]
        if c.is_primary:
            parts.append(" [PRIMARY]")
        if c.last_active_at:
            days_ago = (ref - c.last_active_at.date()).days
            parts.append(f" — last active {c.last_active_at.date()} ({days_ago} days ago)")
            if days_ago > 60:
                parts.append(" ⚠ INACTIVE")
        else:
            parts.append(" — no activity recorded")
        lines.append("".join(parts))
    return "\n".join(lines)


def _subscription_summary(account: Account) -> str:
    by_status: Dict[str, list] = defaultdict(list)
    for s in account.subscriptions:
        line_total = s.quantity * s.unit_price_monthly
        by_status[s.status.value].append((s.product, s.quantity, s.unit_price_monthly, line_total))

    lines = ["SUBSCRIPTIONS:"]
    grand_total = 0.0
    for status in ["active", "paused", "canceled"]:
        items = by_status.get(status, [])
        if not items:
            continue
        status_total = sum(t[3] for t in items)
        grand_total += status_total
        lines.append(f"  {status.capitalize()} ({len(items)}): ${status_total:,.0f}/mo")
        for product, qty, unit, total in items:
            lines.append(f"    - {product}: {qty} × ${unit:,.0f} = ${total:,.0f}/mo")

    lines.append(f"  Total all subscriptions (if all reactivated): ${grand_total:,.0f}/mo")
    lines.append(f"  Stored MRR (revenue of record): ${account.mrr:,.0f}/mo")
    lines.append(f"  Stored ARR: ${account.arr:,.0f}/yr")
    return "\n".join(lines)


def _usage_summary(account: Account) -> str:
    if not account.usage:
        return "USAGE: No usage data available."

    lines = ["USAGE TREND:"]
    first = account.usage[0]
    last = account.usage[-1]
    n = len(account.usage)

    def trend(label: str, first_val: int, last_val: int) -> str:
        if first_val == 0:
            return f"  {label}: {first_val} → {last_val}"
        pct = ((last_val - first_val) / first_val) * 100
        arrow = "↑" if pct > 0 else "↓"
        return f"  {label}: {first_val:,} → {last_val:,} ({arrow}{abs(pct):.0f}%) over {n} months"

    lines.append(trend("Active users", first.active_users, last.active_users))
    lines.append(trend("API calls", first.api_calls, last.api_calls))
    lines.append(trend("Seats used", first.seats_used, last.seats_used))
    lines.append(f"  Seat utilization: {account.seats_active}/{account.seats_purchased}"
                 f" = {account.seats_active / account.seats_purchased * 100:.0f}%"
                 if account.seats_purchased > 0 else "  Seat utilization: N/A")
    return "\n".join(lines)


def _ticket_summary(account: Account, contacts_by_id: Dict[str, Contact]) -> str:
    tickets = account.tickets
    if not tickets:
        return "SUPPORT TICKETS: None."

    by_status: Dict[str, int] = defaultdict(int)
    by_severity: Dict[str, int] = defaultdict(int)
    by_month: Dict[str, int] = defaultdict(int)
    csats: List[int] = []

    for t in tickets:
        by_status[t.status.value] += 1
        by_severity[t.severity.value] += 1
        month_key = t.opened_at.strftime("%Y-%m")
        by_month[month_key] += 1
        if t.csat is not None:
            csats.append(t.csat)

    lines = [f"SUPPORT TICKETS (total: {len(tickets)}):"]
    lines.append(f"  By status: {dict(by_status)}")
    lines.append(f"  By severity: {dict(by_severity)}")

    sorted_months = sorted(by_month.items(), reverse=True)
    month_parts = [f"{m}={c}" for m, c in sorted_months]
    lines.append(f"  By month: {', '.join(month_parts)}")

    if csats:
        avg_csat = sum(csats) / len(csats)
        lines.append(f"  Average CSAT ({len(csats)} rated): {avg_csat:.2f}")

    sorted_tickets = sorted(tickets, key=lambda t: t.opened_at, reverse=True)
    most_recent = sorted_tickets[0]
    lines.append(f"  Most recent ticket: \"{most_recent.subject}\" ({most_recent.opened_at.date()}, {most_recent.severity.value}, {most_recent.status.value})")
    lines.append(f"    Filed by: {_resolve_contact(contacts_by_id, most_recent.contact_id)}")

    sev_order = {"urgent": 0, "high": 1, "medium": 2, "low": 3}
    open_tickets = [t for t in tickets if t.status.value in ("open", "pending")]
    if open_tickets:
        worst = min(open_tickets, key=lambda t: sev_order.get(t.severity.value, 99))
        lines.append(f"  Highest-severity open/pending: \"{worst.subject}\" ({worst.severity.value}, {worst.status.value})")
        lines.append(f"    Filed by: {_resolve_contact(contacts_by_id, worst.contact_id)}")

    return "\n".join(lines)


def _invoice_summary(account: Account, ref: date) -> str:
    if not account.invoices:
        return "INVOICES: None."

    lines = ["INVOICES:"]

    by_currency_status: Dict[str, Dict[str, list]] = defaultdict(lambda: defaultdict(list))
    for inv in account.invoices:
        by_currency_status[inv.currency][inv.status.value].append(inv)

    for currency in sorted(by_currency_status):
        statuses = by_currency_status[currency]
        for status in ["overdue", "open", "draft"]:
            invs = statuses.get(status, [])
            if not invs:
                continue
            total = sum(i.amount for i in invs)
            lines.append(f"  {status.capitalize()} ({currency}):")
            for inv in invs:
                detail = f"    - {inv.number}: {currency} {inv.amount:,.0f} (due {inv.due_at}"
                if status == "overdue":
                    days_overdue = (ref - inv.due_at).days
                    detail += f", {days_overdue} days overdue"
                detail += ")"
                lines.append(detail)
            lines.append(f"  Total {status} ({currency}): {currency} {total:,.0f}")

    return "\n".join(lines)


def _pipeline_summary(account: Account) -> str:
    closed = {OpportunityStage.CLOSED_WON, OpportunityStage.CLOSED_LOST}
    open_opps = [o for o in account.opportunities if o.stage not in closed]

    if not open_opps:
        return "PIPELINE: No open opportunities."

    by_currency: Dict[str, list] = defaultdict(list)
    for o in open_opps:
        by_currency[o.currency].append(o)

    lines = ["PIPELINE (open opportunities):"]
    currencies_seen = sorted(by_currency.keys())

    for currency in currencies_seen:
        opps = by_currency[currency]
        total = sum(o.amount for o in opps)
        symbol = "€" if currency == "EUR" else "$"
        lines.append(f"  {currency}: {symbol}{total:,.0f} total")
        for o in opps:
            lines.append(f"    - {o.name}: {symbol}{o.amount:,.0f} ({o.stage.value}, prob {o.probability})")

    if len(currencies_seen) > 1:
        lines.append("  ⚠ Mixed currencies — do NOT sum across currencies")

    return "\n".join(lines)
