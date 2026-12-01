### LabCX Intelligence

##### Paul Taiwo-Adeyemo

Qualtrics website feedback joined to support tickets and simulated CRM/ERP. Open text is coded against a written codebook. KPIs, drivers, and an AI audit land in DuckDB marts and Python charts you can re-run with one command.

The question is what is driving dissatisfaction, how good the survey data is, and whether the text coding can be trusted.

### Results

From **201** Qualtrics responses (150 used after quality checks) and **4,000** support tickets.

**1. Survey customers are far less satisfied than ticket scores suggest.** 45% of survey responses give CSAT 1 or 2 out of 5, against 8% on rated tickets. Survey NPS is -29.

![Survey vs tickets](results/figures/survey_vs_tickets.png)

**2. 44% of tickets have no CSAT rating.** Coverage is similar across channels (field is lowest at 51%), so ticket CSAT only reflects the customers who chose to answer.

![Rating coverage by channel](results/figures/rating_coverage_by_channel.png)

**3. Slower first response, slightly more low CSAT.** 9.8% for 1-4h vs 7.9% under 1h. The difference is not statistically significant (two-proportion test, p = 0.22), so treat it as a signal to watch. The 4-24h band (4 tickets) is left out.

![Low CSAT by response time](results/figures/low_csat_by_response_time.png)

**4. No single theme dominates.** Website/information and account/billing are joint top at 80 mentions each; every theme sits between 11% and 16% of coded mentions. Theme coding agrees with the human golden set at kappa 0.91 (target 0.70).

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
