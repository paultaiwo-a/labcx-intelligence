### How to run

#### Setup (once)

```bash
git clone https://github.com/paultaiwo-a/labcx-intelligence.git
cd labcx-intelligence

python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

#### Data

Put the Qualtrics export at `data/raw/qualtrics/labcx_qualtrics_export.csv`.

Export from Qualtrics with **Data & Analysis > Export & Import > Export data > CSV**. **Use choice text** is preferred. A numeric-values export also works: rating scales are decoded, and category questions (organization, role, region, channel, topic, resolution, website blockers) are left blank, so the charts that need them are skipped.

#### Run

```bash
python -m src.build
```

Ingests the export, flags quality issues, codes open text, builds DuckDB marts, runs the key driver analysis, and writes charts.

#### Optional live model coding

Copy `.env.example` to `.env`, set `OPENAI_API_KEY`, and `USE_LIVE_LLM=true`. The default run uses a deterministic offline coder so the repo works without a key.

#### Outputs

| Path | What it is |
| --- | --- |
| `data/processed/` | Tidy tables, codes, DuckDB file (local) |
| `results/figures/` | README charts |
| `results/exports/` | KPI, area, driver and theme CSVs |
| `data/golden/golden_set.csv` | Sample for human labelling |

#### Tests

```bash
pytest tests/ -q
```

#### Flow

See `docs/architecture.md`.
