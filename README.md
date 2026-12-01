# LabCX Intelligence

End-to-end customer experience (CX) intelligence for a fictional lab-supply brand, **Vireo Lab Supply**.

A Qualtrics website feedback survey is joined to support tickets and simulated CRM/ERP data. Open-text comments are coded against a written codebook. KPIs, drivers, and audit checks are computed in SQL and Python, then shown in a Python dashboard.

## One-line pitch

Website feedback survey → governed SQL model joined to CRM and operations → audited text coding → Python scorecards and findings a CX manager can act on.

## Architecture

```
Qualtrics export ─┐
Support tickets  ─┼─► Python ingest ─► quality / bias ─► DuckDB marts ─► Python dashboard
CRM / ERP (sim)  ─┘                              │
Open text ─► codebook coding (baseline + LLM) ───┘
                     │
                     └─► golden-set audit + decision log
```

## Data honesty

| Dataset | Nature |
| --- | --- |
| Qualtrics survey export | Real survey responses collected for this project |
| Support tickets | Public synthetic dataset (or regenerable sample) |
| CRM accounts / ERP orders | Simulated with a fixed random seed |

## Stack

Python and SQL (DuckDB) only. Visualizations are Python (Plotly / Streamlit).

## How to run

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python run_pipeline.py   # or: make all
pytest tests/ -q
streamlit run src/dashboard.py
```

Interactive figures are written to `dashboard/figures/*.html`.

## Repo map

- `data/raw/` — Qualtrics and ticket inputs
- `data/synthetic/` — generated CRM/ERP
- `data/golden/` — hand-coded audit sample
- `data/processed/` — tidy tables, codes, marts
- `src/` — ingest, quality, coding, SQL runner, models, dashboard
- `sql/` — DuckDB staging, marts, audit checks
- `docs/` — survey design, KPI definitions, lineage, AI audit
- `site/` — GitHub Pages intercept pop-up demo

## License note

Simulated and demo data are for portfolio demonstration. Ticket source licensing is documented in `docs/data_lineage.md`.
