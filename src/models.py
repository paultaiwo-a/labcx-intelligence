"""Key driver analysis: which service areas move the Net Promoter Score?

Two views, both on valid (non-excluded) responses:
- importance: correlation between satisfaction with an area (1-5) and the 0-10
  recommend score; higher means the area tracks loyalty more closely.
- unique effect: OLS of the recommend score on all eight areas together, so each
  coefficient is the effect of one area holding the others constant.
"""

from __future__ import annotations

import pandas as pd
import statsmodels.api as sm

from src.ingest_qualtrics import AREA_COLUMNS, AREA_SLUGS
from src.paths import PROCESSED

SLUG_TO_AREA = {AREA_SLUGS[q]: AREA_COLUMNS[q] for q in AREA_SLUGS}


def key_drivers(survey: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for slug, area in SLUG_TO_AREA.items():
        pair = survey[[slug, "nps"]].dropna()
        rows.append(
            {
                "area": area,
                "n": len(pair),
                "importance_r": pair[slug].corr(pair["nps"]) if len(pair) > 2 else None,
                "satisfied_pct": (pair[slug] >= 4).mean() if len(pair) else None,
                "avg_score": pair[slug].mean() if len(pair) else None,
            }
        )
    drivers = pd.DataFrame(rows)

    complete = survey[list(SLUG_TO_AREA) + ["nps"]].dropna()
    if len(complete) > len(SLUG_TO_AREA) * 5:
        X = sm.add_constant(complete[list(SLUG_TO_AREA)])
        fit = sm.OLS(complete["nps"], X).fit()
        ols = pd.DataFrame(
            {
                "area": [SLUG_TO_AREA[c] for c in SLUG_TO_AREA],
                "ols_coef": [fit.params[c] for c in SLUG_TO_AREA],
                "ols_pvalue": [fit.pvalues[c] for c in SLUG_TO_AREA],
            }
        )
        drivers = drivers.merge(ols, on="area", how="left")
        drivers["ols_n"] = len(complete)
        drivers["ols_r2"] = fit.rsquared
    return drivers.sort_values("importance_r", ascending=False)


def main() -> None:
    survey = pd.read_csv(PROCESSED / "fact_survey_response.csv")
    valid = survey[~survey["exclude_from_metrics"].astype(bool)]
    drivers = key_drivers(valid)
    drivers.to_csv(PROCESSED / "model_key_drivers.csv", index=False)
    print(f"Wrote key driver table ({len(valid)} valid responses)")


if __name__ == "__main__":
    main()
