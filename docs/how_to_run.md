### How to run

#### Setup (once)

```bash
git clone https://github.com/paultaiwo-a/labcx-intelligence.git
cd labcx-intelligence

python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

#### Run

```bash
python -m src.build
```

Rebuilds synthetic CRM/ERP/tickets (fixed seed), ingests the Qualtrics export already in `data/raw/qualtrics/`, codes text, builds DuckDB marts, fits models, and writes charts.

#### Optional live LLM coding

Copy `.env.example` to `.env`, set `OPENAI_API_KEY`, and `USE_LIVE_LLM=true`. Default run uses a deterministic offline coder so the repo works without a key.

#### Outputs

| Path | What it is |
| --- | --- |
| `data/processed/` | Tidy tables, codes, DuckDB file (local) |
| `results/figures/` | README charts |
| `results/exports/` | KPI / driver / risk CSVs |
| `data/golden/golden_set.csv` | Audit sample |

#### Tests

```bash
pytest tests/ -q
```

#### Flow

See `docs/architecture.md`.
