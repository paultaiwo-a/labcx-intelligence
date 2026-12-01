### Auditing the AI work

How results are explained, defended, and rebuilt **without AI**.

```text
Raw Qualtrics CSV (2,000 responses)
        │
        v
python -m src.build          ← pandas only, no API
  load → QC → keyword themes → analysis → charts
        │
        v
python -m src.audit          ← prints counts; writes Excel + labelling files
        │
        ├─► Excel COUNTIFS  → same NPS as the pipeline
        └─► You label ~100 comments (codebook only)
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
