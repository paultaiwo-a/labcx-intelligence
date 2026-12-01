### LabCX Intelligence

##### Paul Taiwo-Adeyemo

A Qualtrics customer survey for Vireo Lab Supply, a laboratory equipment and consumables supplier, run through a reproducible pipeline: quality checks, open-text coding against a written codebook, DuckDB marts, a key driver model and pandas/matplotlib charts, all rebuilt with one command.

The questions: how loyal are customers, which parts of the service drive that, what do customers say in their own words, and how clean is the survey data.

### Results

From **2,000** survey responses, **1,640** used after quality checks.

**1. NPS is +27.** Half of customers are promoters (9-10) and 22% are detractors (0-6). 65% are satisfied overall, 8% are dissatisfied, 68% are likely to buy again and 14% are considering other suppliers.

![NPS distribution](results/figures/nps_distribution.png)

**2. Every service area sits at about 50% satisfied.** The spread between areas is small (49% to 51%). Ordering and delivery has the most dissatisfied customers at 24%; the rest are 19% to 22%.

![Satisfaction by area](results/figures/area_satisfaction.png)

**3. Speed of response, product quality and technical support expertise track loyalty most closely** (correlation 0.74, 0.71 and 0.70 with the 0-10 recommend score). Together the eight areas explain 78% of the variation in recommend scores (OLS, n=790 who rated every area). Holding the other areas constant, pricing and service and repair add little (p > 0.05).

![Key drivers](results/figures/key_drivers.png)

**4. Product quality is both the most praised and the most criticised topic.** It is 24% of improvement comments (cracked vial caps, inconsistent column batches, detector failures) and 40% of what customers value. Technical support expertise is second on both sides. Speed of response is mostly praise (19% of valued comments vs 9% of improvement comments).

![Comment themes](results/figures/comment_themes.png)

**5. Survey data quality.** 360 responses (18%) are excluded from the scores: 120 did not finish, 100 were speeders (under a third of the median time) and 140 failed the attention check. A further 126 gave the same answer to every area and are flagged but kept. People who dropped out scored about the same on the early questions as those who finished (NPS +26 vs +28), so dropping them is unlikely to bias the results.

#### Not yet in the results

- **Breakdowns by organization type, role, region, contact channel, topic and resolution.** This export stores those answers as numeric codes, and the code-to-answer mapping cannot be recovered from the data alone. Rating scales were decoded because their direction could be checked against the recommend score. Re-exporting with "Use choice text" adds these breakdowns automatically (NPS by organization, NPS by resolution, website blockers).
- **Accuracy of the comment coding.** The model and keyword coders agree closely (kappa 0.98), but that only shows consistency. `data/golden/golden_set.csv` holds 156 comments for blind human labelling; agreement with a person is reported once it is filled in.

Exports after build: `results/exports/`. DuckDB file is local: `data/processed/labcx.duckdb`.

### Layout

```text
src/            pipeline steps: ingest, quality, coding, evaluate, models, charts
sql/            DuckDB staging, marts, audit checks
docs/           architecture, how to run, data dictionary, codebook
prompts/        comment coding prompt
results/        figures (shared); exports (local after build)
data/raw/       Qualtrics export
data/golden/    comment sample for human labelling
site/           website intercept pop-up demo
```

### Data

| Dataset | Nature |
| --- | --- |
| Qualtrics export | Customer survey, 2,000 responses, numeric-code export |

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
