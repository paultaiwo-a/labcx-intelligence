### LabCX Intelligence

##### Paul Taiwo-Adeyemo

Analysis of a Qualtrics customer survey for Vireo Lab Supply, a laboratory equipment and consumables supplier, using pandas and matplotlib.

The questions: how loyal are customers, which parts of the service drive that, and what do customers say in their own words.

### Results

From **2,000** survey responses, **1,640** used after quality checks.

**1. NPS is +27.** Half of customers are promoters (9-10) and 22% are detractors (0-6). 65% are satisfied overall, 8% are dissatisfied, 68% are likely to buy again and 14% are considering other suppliers.

![NPS distribution](results/figures/nps_distribution.png)

**2. Every service area sits at about 50% satisfied.** The spread between areas is small (49% to 51%). Ordering and delivery has the most dissatisfied customers at 24%; the rest are 19% to 22%.

![Satisfaction by area](results/figures/area_satisfaction.png)

**3. Speed of response, product quality and technical support expertise track loyalty most closely** (correlation 0.74, 0.71 and 0.70 with the 0-10 recommend score).

![Key drivers](results/figures/key_drivers.png)

**4. Product quality is both the most praised and the most criticised topic.** It is 24% of improvement comments (cracked vial caps, inconsistent column batches, detector failures) and 40% of what customers value. Technical support expertise is second on both sides. Speed of response is mostly praise (19% of valued comments vs 9% of improvement comments).

![Comment themes](results/figures/comment_themes.png)

**5. Data quality.** 360 responses (18%) are left out of the scores: 120 did not finish, 100 were speeders (under a third of the median time) and 140 failed the attention check. Another 126 gave the same answer to every area; they are flagged but kept.

### How it works

```text
src/ingest_qualtrics.py   load the export, decode rating scales
src/quality_flags.py      partial, speeder, attention check, straight-lining
src/code_comments.py      keyword themes and sentiment for comments
src/analysis.py           NPS, satisfaction by area, key drivers, theme shares
src/charts.py             the four charts above
src/build.py              runs everything
```

Docs: `docs/codebook.md` (comment themes), `docs/data_dictionary.md` (columns). Data notes: `data/raw/qualtrics/README.md`. `site/` holds a demo of the website survey pop-up.

### How to run

```bash
git clone https://github.com/paultaiwo-a/labcx-intelligence.git
cd labcx-intelligence
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m src.build
pytest -q
```
