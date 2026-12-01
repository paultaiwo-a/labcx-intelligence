### Data dictionary

Tables written to `data/processed/` by `python -m src.build`.

#### `survey.csv` (one row per response)

| Column | Source | Notes |
| --- | --- | --- |
| response_id | ResponseId | Row number (`row_00001`...) when the export leaves it blank |
| finished, duration_seconds | Qualtrics | Used for quality checks |
| nps | Q8_1 | 0-10 likelihood to recommend |
| csat | Q9 | Overall satisfaction, 1-5 |
| buy_again | Q10 | Likelihood to buy again, 1-5 |
| considering_others | Q11 | Considering other suppliers |
| one column per area | Q12_1 to Q12_8 | Satisfaction 1-5; "Not applicable" is blank |
| attention_check | Q12_9 | Should be "Satisfied" |
| ease | Q16 | 1 = extremely difficult, 5 = extremely easy |
| improve_comment, nine_ten_comment, value_comment | Q20, Q21, Q22 | Open text |
| partial, speeder, failed_attention_check | Quality | Any of these sets `exclude` |
| straight_line | Quality | Same answer for every area; flagged, not excluded |

#### Other tables (valid responses only)

| File | Contents |
| --- | --- |
| `comments.csv` | One row per comment with theme and sentiment |
| `kpis.csv` | NPS, promoter and detractor shares, overall satisfaction, buy again, considering others |
| `area_satisfaction.csv` | Dissatisfied / neutral / satisfied share per area |
| `key_drivers.csv` | Correlation of each area with the recommend score |
| `comment_themes.csv` | Theme shares for improvement vs value comments |

NPS = % promoters (9-10) minus % detractors (0-6).
