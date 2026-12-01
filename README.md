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

```mermaid
flowchart TD
    A["<b>1. Customer survey</b><br/>Qualtrics export<br/>2,000 responses"]
    B["<b>2. Load and decode</b><br/>Rating scales turned into scores<br/><i>ingest_qualtrics.py</i>"]
    C["<b>3. Quality checks</b><br/>Remove 120 unfinished, 100 too fast,<br/>140 failed attention check<br/><i>quality_flags.py</i>"]
    D["<b>1,640 valid responses</b>"]
    E["<b>4a. Ratings</b><br/>Recommend score (0-10),<br/>satisfaction with 8 service areas"]
    F["<b>4b. Comments</b><br/>959 comments tagged with a theme<br/>and positive / negative<br/><i>code_comments.py</i>"]
    G["<b>5. Analysis</b><br/>NPS, satisfaction by area,<br/>key drivers, comment themes<br/><i>analysis.py</i>"]
    H["<b>6. Charts</b><br/>4 charts<br/><i>charts.py</i>"]
    I["<b>7. Results</b><br/>NPS +27, key drivers,<br/>what to fix first<br/><i>README</i>"]
    J["<b>8. Audit (no AI)</b><br/>Excel COUNTIFS + blind labels<br/><i>audit.py</i>"]

    A --> B --> C --> D
    D --> E
    D --> F
    E --> G
    F --> G
    G --> H --> I
    I --> J

    classDef data fill:#D9DEE4,stroke:#9a9a9a,color:#333333
    classDef step fill:#ffffff,stroke:#1F4E79,stroke-width:1.5px,color:#333333
    classDef result fill:#1F4E79,stroke:#1F4E79,color:#ffffff
    classDef check fill:#ffffff,stroke:#E07A5F,stroke-width:1.5px,color:#333333
    class A,D data
    class B,E,F,G,H step
    class C,J check
    class I result
```

All code is in `src/`. `src/build.py` runs every step in order.

### Auditing the AI work

AI helped draft code and docs. It does not own the findings. How to audit **this** work without AI:

```mermaid
flowchart TD
    A["Raw survey"] --> B["python -m src.build<br/>no AI"]
    B --> C["python -m src.audit"]
    C --> D["Excel COUNTIFS<br/>NPS +27.4"]
    C --> E["You label 100 comments<br/>codebook only"]
    D --> F["Defended without AI"]
    E --> F
```

Hand-check NPS: **812** promoters − **363** detractors over **1,640** valid → **+27.4**.  
Full write-up and Excel formulas: **`docs/ai_audit.md`**.

Docs: `docs/codebook.md` (comment themes), `docs/data_dictionary.md` (columns), `docs/ai_audit.md` (no-AI checks). Data notes: `data/raw/qualtrics/README.md`. `site/` holds a demo of the website survey pop-up.

### How to run

```bash
git clone https://github.com/paultaiwo-a/labcx-intelligence.git
cd labcx-intelligence
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m src.build
python -m src.audit
pytest -q
```
