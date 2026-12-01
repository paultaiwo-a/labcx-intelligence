### Auditing the AI work

How results are explained, defended, and rebuilt **without AI**.

```mermaid
flowchart TD
    A["<b>1. Raw survey</b><br/>Qualtrics CSV<br/>2,000 responses"]
    B["<b>2. Build pipeline</b><br/>python -m src.build<br/>no API / no model required"]
    C["<b>3. Audit counts</b><br/>python -m src.audit<br/>valid, promoters, detractors, NPS"]
    D["<b>4a. Excel hand-check</b><br/>COUNTIFS on excel_check_survey.csv<br/>must match NPS +27.4"]
    E["<b>4b. Blind labels</b><br/>You tag 100 comments<br/>codebook only — no peeking"]
    F["<b>5. Defended</b><br/>Numbers rebuild without AI<br/>keyword agreement when labeled"]

    A --> B --> C
    C --> D
    C --> E
    D --> F
    E --> F

    classDef data fill:#D9DEE4,stroke:#9a9a9a,color:#333333
    classDef step fill:#ffffff,stroke:#1F4E79,stroke-width:1.5px,color:#333333
    classDef check fill:#ffffff,stroke:#E07A5F,stroke-width:1.5px,color:#333333
    classDef result fill:#1F4E79,stroke:#1F4E79,color:#ffffff
    class A data
    class B,C step
    class D,E check
    class F result
```

### What AI did vs what you decide

| AI drafted | You decide / check |
| --- | --- |
| Most pipeline code, charts, README drafts | QC rules (unfinished, speeder, attention check) |
| First-pass keyword lists | Theme meanings (`docs/codebook.md`) |
| Suggested wording | Which findings ship |

### Mistakes caught here

| What showed up | What checking found | Fix |
| --- | --- | --- |
| Theme kappa from auto “human” labels | Circular: graded against the same rule family | Dropped; blind labels are pending |
| Blank ResponseId breaking joins | Export left IDs empty; joins failed silently | Row fallback IDs + uniqueness checks |
| Decoding every survey code | Category codes (org, role…) not verifiable from data | Only decode scales proven vs recommend score |
| Treating AI wording as findings | Findings must match recomputed tables | README numbers tied to `analysis.py` outputs |

### Reproduce without AI

**1. Pipeline counts** (`python -m src.audit`)

| Piece | Count |
| --- | ---: |
| Raw rows | 2,000 |
| Valid for KPIs | 1,640 |
| Promoters (9–10) | 812 |
| Passives (7–8) | 465 |
| Detractors (0–6) | 363 |
| **NPS** | **(812 − 363) / 1,640 × 100 = +27.4** |

**2. CSAT decode proof** — mean recommend score rises with CSAT (1 → ~3.7, 5 → ~9.7). Scale direction comes from the data.

**3. Excel** — open `data/hand_check/excel_check_survey.csv`.

| Cell / measure | Formula |
| --- | --- |
| Helper `H2` (fill down) | `=IF(D2=FALSE,1,0)` |
| Valid n | `=SUM(H:H)` |
| Promoters | `=COUNTIFS(H:H,1,B:B,">=9")` |
| Detractors | `=COUNTIFS(H:H,1,B:B,"<=6")` |
| NPS | `=(promoters-detractors)/valid_n*100` |

Must match **+27.4**.

**4. Blind comment labels** — `data/hand_check/comments_to_label.csv`  
Fill `human_theme` from `docs/codebook.md` only. Do not look at coded themes first.  
Re-run `python -m src.audit` for agreement. Until you label: **pending**.

### Interview line

“I treat AI like a junior analyst. The pipeline runs with no AI. I rebuild NPS in Excel — 812 promoters, 363 detractors, 1,640 valid → +27.4. Themes follow a written codebook; I label a sample myself. AI helped write code; it doesn’t own the numbers.”
