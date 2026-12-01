### LabCX Intelligence

##### Paul Taiwo-Adeyemo

Qualtrics website feedback joined to support tickets and simulated CRM/ERP. Open text is coded against a written codebook. KPIs, drivers, and an AI audit land in DuckDB marts and Python charts you can re-run with one command.

The question is what is driving dissatisfaction, how good the survey data is, and whether the text coding can be trusted.

### Results

From **201** Qualtrics responses (149 in KPI denominators after QC) and **4,000** tickets. Charts in `results/figures/`.

**1. Response time tracks low CSAT**: slower first-response bands show higher low-CSAT rates on rated tickets.

![Low CSAT by response time](results/figures/low_csat_by_response_time.png)

**2. Rating coverage is incomplete**: rating rate differs by channel, so raw ticket CSAT can look healthier than the full book of work.

![Rating coverage by channel](results/figures/rating_coverage_by_channel.png)

**3. Open-text themes**: codebook coding of ticket subjects and survey comments; golden-set theme kappa ≈ **0.91** (bar 0.70).

![Theme volume](results/figures/theme_volume.png)

Exports after build: `results/exports/`. DuckDB file is local: `data/processed/labcx.duckdb`.

### Layout

```text
src/            build, insights, viz, evaluate, models
src/*.py        ingest → quality → bias → code → SQL → models
sql/            DuckDB staging, marts, audit checks
docs/           architecture, how to run, data dictionary, codebook
results/        figures (shared); exports (local after build)
data/raw/       Qualtrics export (+ generated tickets)
site/           website intercept pop-up demo
```

### Data

| Dataset | Nature |
| --- | --- |
| Qualtrics export | Real survey responses for this project |
| Support tickets | Simulated (fixed seed) |
| CRM accounts / ERP orders | Simulated (fixed seed) |

Flow: `docs/architecture.md`. Run guide: `docs/how_to_run.md`. Columns: `docs/data_dictionary.md`. Coding: `docs/codebook.md`.

### How to run

Full steps: **`docs/how_to_run.md`**.

```bash
git clone https://github.com/paultaiwo-a/labcx-intelligence.git
cd labcx-intelligence
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m src.build
```
