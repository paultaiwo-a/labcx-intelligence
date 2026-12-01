### LabCX Intelligence

##### Paul Taiwo-Adeyemo

Qualtrics website feedback joined to support tickets and simulated CRM/ERP. Open text is coded against a written codebook. KPIs, drivers, and an AI audit land in DuckDB marts and Python charts you can re-run with one command.

The question is what is driving dissatisfaction, how good the survey data is, and whether the text coding can be trusted.

### Results

![LabCX at a glance](results/figures/at_a_glance.png)

**In one sentence:** customers who answer the survey are much less happy than support ticket scores suggest, almost half of tickets never get rated, and no single topic explains the problem.

| # | What we found | What it means | Suggested action |
| --- | --- | --- | --- |
| 1 | Survey NPS is **-29**; **45%** of survey answers are unhappy (1 or 2 out of 5) | Customers feel much worse than the **8%** unhappy rate on support tickets suggests | Treat ticket CSAT as an optimistic view; track survey NPS as the main health score |
| 2 | **44%** of support tickets are never rated | Ticket satisfaction only hears from about half of customers | Raise rating rates (follow-up reminder, one-click rating) before relying on ticket CSAT |
| 3 | Replies after 1 hour: **9.8%** unhappy vs **7.9%** under 1 hour | Small gap, not yet proven (could be chance) | Keep monitoring; do not use it alone to justify staffing changes |
| 4 | Topics are spread evenly (11% to 16% each); website and billing lead | There is no single fix; several areas need attention | Start with website content and account/billing, the two most mentioned |
| 5 | AI topic tags agree with human coders at **0.91** (bar 0.70) | The automatic coding is reliable enough to use | Keep the golden-set check in CI so drift is caught |

Base: **201** survey responses (**150** used in scores after quality checks) and **4,000** support tickets.

#### 1. Almost half of tickets never get a rating

![Rating coverage by channel](results/figures/rating_coverage_by_channel.png)

#### 2. Slower first replies: slightly more unhappy customers

![Low CSAT by response time](results/figures/low_csat_by_response_time.png)

#### 3. What customers talk about

![Theme volume](results/figures/theme_volume.png)

<details>
<summary>Glossary: what the terms mean</summary>

- **NPS (Net Promoter Score):** % of customers who would recommend us (9 or 10 out of 10) minus % who would not (0 to 6). Ranges from -100 to +100; below 0 means more critics than fans.
- **CSAT:** satisfaction score from 1 to 5. "Unhappy" means a score of 1 or 2.
- **Rating rate:** share of tickets where the customer left a score at all.
- **Agreement (Cohen's kappa):** how often the AI picks the same topic as a human, adjusted for lucky guesses. 1.00 is perfect; 0.70 or more is the usual bar for "trustworthy".
- **p-value:** chance of seeing a gap this big if there were really no difference. Below 0.05 is the usual bar for "real".

</details>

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
