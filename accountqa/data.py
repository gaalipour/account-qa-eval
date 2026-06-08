"""Load and validate the account dataset.

Accounts live as one JSON file per account under ``data/accounts/``. Each file
is validated against :class:`accountqa.schema.Account` on load, so malformed or
schema-violating data raises immediately rather than surfacing as a confusing
agent answer later.
"""

from __future__ import annotations

import json
from pathlib import Path

from accountqa.schema import Account

# ``__file__`` is ``<repo>/accountqa/data.py`` so the data directory is one
# level up.
DEFAULT_DATA_DIR: Path = Path(__file__).resolve().parent.parent / "data" / "accounts"


def _accounts_dir(data_dir: Path | None) -> Path:
    directory = data_dir if data_dir is not None else DEFAULT_DATA_DIR
    if not directory.is_dir():
        raise FileNotFoundError(f"Account data directory not found: {directory}")
    return directory


def load_account_file(path: Path) -> Account:
    """Load and validate a single account JSON file."""
    raw = json.loads(path.read_text(encoding="utf-8"))
    return Account.model_validate(raw)


def load_accounts(data_dir: Path | None = None) -> dict[str, Account]:
    """Load every account in ``data_dir`` keyed by account id."""
    directory = _accounts_dir(data_dir)
    accounts: dict[str, Account] = {}
    for path in sorted(directory.glob("*.json")):
        account = load_account_file(path)
        if account.id in accounts:
            raise ValueError(f"Duplicate account id '{account.id}' in {path}")
        accounts[account.id] = account
    if not accounts:
        raise FileNotFoundError(f"No account JSON files found in {directory}")
    return accounts


def load_account(account_id: str, data_dir: Path | None = None) -> Account:
    """Load a single account by id, raising ``KeyError`` if it is missing."""
    accounts = load_accounts(data_dir)
    try:
        return accounts[account_id]
    except KeyError as exc:
        known = ", ".join(sorted(accounts)) or "<none>"
        raise KeyError(f"Unknown account id '{account_id}'. Known ids: {known}") from exc
