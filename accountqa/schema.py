"""Strongly-typed schema for B2B account data.

This is the contract for everything the agent reasons about. Each JSON file in
``data/accounts/`` is validated against these models at load time (unknown
fields are rejected), so any drift between the data and the schema fails fast.

Money is in whole currency units (US dollars) as ``float``. A calendar day
(contract start, invoice due date) uses ``datetime.date``; a moment in time (a
ticket being opened, an activity occurring) uses ``datetime.datetime``.
"""

from __future__ import annotations

from datetime import date, datetime
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field


class PlanTier(str, Enum):
    FREE = "free"
    STARTER = "starter"
    PRO = "pro"
    BUSINESS = "business"
    ENTERPRISE = "enterprise"


class AccountStatus(str, Enum):
    TRIAL = "trial"
    ACTIVE = "active"
    SUSPENDED = "suspended"
    CHURNED = "churned"


class ContactRole(str, Enum):
    ECONOMIC_BUYER = "economic_buyer"
    DECISION_MAKER = "decision_maker"
    CHAMPION = "champion"
    END_USER = "end_user"
    BLOCKER = "blocker"


class SubscriptionStatus(str, Enum):
    ACTIVE = "active"
    CANCELED = "canceled"
    PAUSED = "paused"


class TicketCategory(str, Enum):
    BUG = "bug"
    BILLING = "billing"
    HOW_TO = "how_to"
    FEATURE_REQUEST = "feature_request"
    OUTAGE = "outage"


class TicketSeverity(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"


class TicketStatus(str, Enum):
    OPEN = "open"
    PENDING = "pending"
    RESOLVED = "resolved"
    CLOSED = "closed"


class InvoiceStatus(str, Enum):
    DRAFT = "draft"
    OPEN = "open"
    PAID = "paid"
    OVERDUE = "overdue"
    VOID = "void"


class OpportunityType(str, Enum):
    NEW_BUSINESS = "new_business"
    EXPANSION = "expansion"
    RENEWAL = "renewal"


class OpportunityStage(str, Enum):
    DISCOVERY = "discovery"
    PROPOSAL = "proposal"
    NEGOTIATION = "negotiation"
    CLOSED_WON = "closed_won"
    CLOSED_LOST = "closed_lost"


class ActivityType(str, Enum):
    CALL = "call"
    EMAIL = "email"
    MEETING = "meeting"
    QBR = "qbr"
    NOTE = "note"
    SUPPORT = "support"


class _Model(BaseModel):
    """Base model that forbids unknown fields so data/schema drift fails fast."""

    model_config = ConfigDict(extra="forbid")


class Contact(_Model):
    id: str
    name: str
    title: str
    email: str
    role: ContactRole
    is_primary: bool = False
    last_active_at: datetime | None = None


class UsageMonth(_Model):
    """A single month of product-usage telemetry."""

    month: str = Field(description="Calendar month in YYYY-MM form, e.g. 2026-04.")
    active_users: int = Field(ge=0)
    api_calls: int = Field(ge=0)
    seats_used: int = Field(ge=0)


class Subscription(_Model):
    """A single billed product line on the account."""

    id: str
    product: str
    quantity: int = Field(ge=0)
    unit_price_monthly: float = Field(ge=0)
    status: SubscriptionStatus
    start_date: date
    end_date: date | None = None


class SupportTicket(_Model):
    id: str
    subject: str
    category: TicketCategory
    severity: TicketSeverity
    status: TicketStatus
    opened_at: datetime
    resolved_at: datetime | None = None
    contact_id: str | None = None
    csat: int | None = Field(default=None, ge=1, le=5)


class Invoice(_Model):
    id: str
    number: str
    amount: float = Field(ge=0)
    currency: str = "USD"
    issued_at: date
    due_at: date
    paid_at: date | None = None
    status: InvoiceStatus


class Opportunity(_Model):
    id: str
    name: str
    type: OpportunityType
    stage: OpportunityStage
    amount: float = Field(ge=0, description="Annual contract value of the deal.")
    currency: str = "USD"
    probability: float = Field(ge=0, le=1)
    created_at: date
    close_date: date | None = None
    owner: str


class Activity(_Model):
    id: str
    type: ActivityType
    timestamp: datetime
    summary: str
    author: str
    contact_id: str | None = None


class Account(_Model):
    """The full state of a single B2B account.

    This is the unit of work the agent answers questions about: one account,
    with all of its related entities embedded.
    """

    id: str
    name: str
    industry: str
    region: str
    website: str
    employee_count: int = Field(ge=0)

    plan_tier: PlanTier
    status: AccountStatus
    health_score: int = Field(ge=0, le=100, description="0 (critical) .. 100 (healthy).")

    seats_purchased: int = Field(ge=0)
    seats_active: int = Field(ge=0)

    mrr: float = Field(ge=0, description="Monthly recurring revenue of record.")
    arr: float = Field(ge=0, description="Annual recurring revenue of record.")

    csm_owner: str = Field(description="Customer success manager who owns the account.")
    account_exec: str = Field(description="Account executive who owns commercials.")

    created_at: date
    contract_start: date
    contract_end: date
    renewal_date: date

    contacts: list[Contact] = Field(default_factory=list)
    subscriptions: list[Subscription] = Field(default_factory=list)
    usage: list[UsageMonth] = Field(default_factory=list)
    tickets: list[SupportTicket] = Field(default_factory=list)
    invoices: list[Invoice] = Field(default_factory=list)
    opportunities: list[Opportunity] = Field(default_factory=list)
    activities: list[Activity] = Field(default_factory=list)
