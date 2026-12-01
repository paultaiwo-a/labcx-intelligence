"""Generate simulated CRM accounts, ERP orders, and support tickets (fixed seed)."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from src.paths import ACCOUNTS_CSV, ORDERS_CSV, RAW, TICKETS_RAW

SEED = 42
N_ACCOUNTS = 400
N_ORDERS = 4000
N_TICKETS = 4000

ORG_TYPES = ["Academic", "Pharma", "Biotech", "Clinical", "Other"]
REGIONS = ["Canada", "United States", "Europe", "Asia-Pacific", "Latin America"]
ACCOUNT_TYPES = ["Strategic", "Enterprise", "Mid-market", "SMB"]
PRODUCT_CATEGORIES = [
    "Consumables",
    "Instruments",
    "Software",
    "Service contract",
    "Training",
]
CHANNELS = ["email", "phone", "chat", "portal", "field"]
QUEUES = ["tier1", "tier2", "billing", "field_service", "onboarding"]
PRIORITIES = ["low", "medium", "high", "urgent"]

SUBJECTS_BY_THEME = {
    "Response time": [
        "Waiting three days for a reply on open ticket",
        "Slow follow-up after initial acknowledgment",
        "Resolution took longer than promised SLA",
        "No update for 48 hours on urgent issue",
    ],
    "Communication": [
        "Unclear status updates from support",
        "Tone of reply felt dismissive",
        "Never received promised callback",
        "Conflicting information from two agents",
    ],
    "Technical expertise": [
        "Answer did not fix instrument calibration error",
        "Had to escalate twice for correct solution",
        "Agent unfamiliar with software workflow",
        "Wrong troubleshooting steps provided",
    ],
    "Product or software defect": [
        "Software crashes when exporting assay results",
        "Instrument firmware bug after latest update",
        "Broken feature in ordering portal",
        "Error code 500 on login to analytics app",
    ],
    "Account, access and billing": [
        "Cannot reset portal password",
        "Invoice charged wrong contract rate",
        "Permissions missing for lab manager role",
        "Refund for cancelled order not processed",
    ],
    "Website and information": [
        "Cannot find product documentation online",
        "Search results do not match catalog items",
        "Website navigation confusing for reorders",
        "Spec sheet PDF link is broken",
    ],
    "Ordering and delivery": [
        "Backorder on critical consumables",
        "Shipment arrived incomplete",
        "Quote took too long to approve",
        "Wrong item delivered against PO",
    ],
}


def generate_accounts(rng: np.random.Generator) -> pd.DataFrame:
    rows = []
    for i in range(N_ACCOUNTS):
        org = rng.choice(ORG_TYPES, p=[0.22, 0.28, 0.25, 0.15, 0.10])
        region = rng.choice(REGIONS, p=[0.25, 0.35, 0.20, 0.15, 0.05])
        acct_type = rng.choice(ACCOUNT_TYPES, p=[0.10, 0.25, 0.35, 0.30])
        base_acv = {"Strategic": 250000, "Enterprise": 120000, "Mid-market": 45000, "SMB": 12000}[
            acct_type
        ]
        acv = int(rng.lognormal(mean=np.log(base_acv), sigma=0.35))
        rows.append(
            {
                "account_id": f"A{i:04d}",
                "org_type": org,
                "region": region,
                "account_type": acct_type,
                "annual_contract_value": acv,
                "tenure_months": int(rng.integers(3, 120)),
            }
        )
    return pd.DataFrame(rows)


def generate_orders(rng: np.random.Generator, accounts: pd.DataFrame) -> pd.DataFrame:
    account_ids = accounts["account_id"].tolist()
    start = pd.Timestamp("2024-01-01")
    rows = []
    for i in range(N_ORDERS):
        opened = start + pd.Timedelta(days=int(rng.integers(0, 700)))
        rows.append(
            {
                "order_id": f"O{i:05d}",
                "account_id": rng.choice(account_ids),
                "order_date": opened.date().isoformat(),
                "product_category": rng.choice(PRODUCT_CATEGORIES),
                "amount_cad": round(float(rng.lognormal(mean=7.2, sigma=0.8)), 2),
                "days_late": int(max(0, rng.normal(1.5, 4))),
            }
        )
    return pd.DataFrame(rows)


def generate_tickets(rng: np.random.Generator, accounts: pd.DataFrame) -> pd.DataFrame:
    account_ids = accounts["account_id"].tolist()
    themes = list(SUBJECTS_BY_THEME.keys())
    start = pd.Timestamp("2024-01-01")
    rows = []
    for i in range(N_TICKETS):
        theme = rng.choice(themes)
        subject = rng.choice(SUBJECTS_BY_THEME[theme])
        opened = start + pd.Timedelta(
            days=int(rng.integers(0, 700)),
            minutes=int(rng.integers(0, 24 * 60)),
        )
        channel = rng.choice(CHANNELS, p=[0.35, 0.25, 0.20, 0.15, 0.05])
        priority = rng.choice(PRIORITIES, p=[0.25, 0.40, 0.25, 0.10])
        queue = rng.choice(QUEUES)
        first_response = max(5, int(rng.lognormal(mean=3.5 if priority != "urgent" else 2.8, sigma=0.7)))
        resolved = rng.random() < 0.82
        resolution_hours = None
        resolved_at = pd.NaT
        if resolved:
            resolution_hours = max(1.0, float(rng.lognormal(mean=3.0, sigma=0.9)))
            resolved_at = opened + pd.Timedelta(hours=resolution_hours)
        reopened = bool(resolved and rng.random() < 0.08)

        # Missing CSAT stays missing — never invent a happy default.
        rated = rng.random() < 0.55
        if rated:
            # Slightly worse CSAT when response is slow or theme is painful.
            base = 4.1
            if first_response > 240:
                base -= 0.8
            if theme in {"Response time", "Product or software defect"}:
                base -= 0.5
            if priority == "urgent":
                base -= 0.2
            csat = int(np.clip(round(rng.normal(base, 1.0)), 1, 5))
        else:
            csat = pd.NA

        rows.append(
            {
                "ticket_id": f"T{i:05d}",
                "account_id": rng.choice(account_ids),
                "opened_at": opened.isoformat(sep=" "),
                "channel": channel,
                "queue": queue,
                "priority": priority,
                "subject": subject,
                "theme_planted": theme,
                "first_response_min": first_response,
                "resolved_at": "" if pd.isna(resolved_at) else resolved_at.isoformat(sep=" "),
                "reopened": reopened,
                "csat": csat,
            }
        )
    return pd.DataFrame(rows)


def main() -> None:
    rng = np.random.default_rng(SEED)
    accounts = generate_accounts(rng)
    orders = generate_orders(rng, accounts)
    tickets = generate_tickets(rng, accounts)

    accounts.to_csv(ACCOUNTS_CSV, index=False)
    orders.to_csv(ORDERS_CSV, index=False)
    TICKETS_RAW.parent.mkdir(parents=True, exist_ok=True)
    # Persist tickets without the planted theme column in raw (kept for audit later).
    tickets.drop(columns=["theme_planted"]).to_csv(TICKETS_RAW, index=False)
    planted = tickets[["ticket_id", "theme_planted"]]
    planted_path = Path(RAW) / "tickets" / "ticket_theme_planted.csv"
    planted.to_csv(planted_path, index=False)

    print(f"Wrote {len(accounts)} accounts -> {ACCOUNTS_CSV}")
    print(f"Wrote {len(orders)} orders -> {ORDERS_CSV}")
    print(f"Wrote {len(tickets)} tickets -> {TICKETS_RAW}")


if __name__ == "__main__":
    main()
