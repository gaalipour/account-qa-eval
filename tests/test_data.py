"""Tests that the shipped dataset loads and validates against the schema."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from accountqa.data import load_account, load_accounts
from accountqa.schema import Account


def test_all_accounts_load() -> None:
    accounts = load_accounts()
    assert set(accounts) == {"acme", "globex", "initech", "umbrella", "vandelay", "hooli"}
    assert all(isinstance(a, Account) for a in accounts.values())


def test_account_ids_match_filenames() -> None:
    for account_id, account in load_accounts().items():
        assert account.id == account_id


def test_unknown_account_raises() -> None:
    with pytest.raises(KeyError):
        load_account("does-not-exist")


def test_schema_rejects_unknown_fields() -> None:
    # extra="forbid" means data/schema drift fails loudly rather than silently.
    payload = load_account("initech").model_dump()
    payload["surprise_field"] = True
    with pytest.raises(ValidationError):
        Account.model_validate(payload)
