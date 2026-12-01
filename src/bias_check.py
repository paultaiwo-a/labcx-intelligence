"""Non-response / selection bias checks and simple survey weights."""

from __future__ import annotations

import pandas as pd

from src.paths import ACCOUNTS_CSV, PROCESSED


def ticket_rating_bias(tickets: pd.DataFrame) -> pd.DataFrame:
    df = tickets.copy()
    df["is_rated"] = df["csat"].notna()
    rows = []
    for dim in ["channel", "priority"]:
        for key, grp in df.groupby(dim):
            rated = grp[grp["is_rated"]]
            unrated = grp[~grp["is_rated"]]
            rows.append(
                {
                    "dimension": dim,
                    "level": key,
                    "n": len(grp),
                    "rating_rate": round(len(rated) / len(grp), 4) if len(grp) else None,
                    "mean_csat_rated": round(rated["csat"].mean(), 3) if len(rated) else None,
                    "n_unrated": len(unrated),
                }
            )
    return pd.DataFrame(rows)


def survey_mix_vs_crm(survey: pd.DataFrame, accounts: pd.DataFrame) -> pd.DataFrame:
    valid = survey[~survey.get("exclude_from_metrics", False)].copy()
    # Map survey org labels toward CRM org_type vocabulary where possible.
    org_map = {
        "Academic research": "Academic",
        "Academic": "Academic",
        "Pharmaceutical": "Pharma",
        "Pharma": "Pharma",
        "Biotechnology": "Biotech",
        "Biotech": "Biotech",
        "Clinical laboratory": "Clinical",
        "Clinical": "Clinical",
        "Other": "Other",
    }
    valid["org_type_std"] = valid["org_type"].map(org_map).fillna("Other")

    survey_mix = valid["org_type_std"].value_counts(normalize=True).rename("survey_share")
    crm_mix = accounts["org_type"].value_counts(normalize=True).rename("crm_share")
    mix = pd.concat([survey_mix, crm_mix], axis=1).fillna(0.0).reset_index()
    mix = mix.rename(columns={"index": "org_type"})
    if "org_type" not in mix.columns:
        mix = mix.rename(columns={mix.columns[0]: "org_type"})
    mix["weight_raw"] = mix["crm_share"] / mix["survey_share"].replace(0, pd.NA)
    weights = mix["weight_raw"].clip(upper=5)
    mix["raked_weight"] = weights.fillna(1.0).astype(float)
    return mix


def attach_survey_weights(survey: pd.DataFrame, mix: pd.DataFrame) -> pd.DataFrame:
    org_map = {
        "Academic research": "Academic",
        "Academic": "Academic",
        "Pharmaceutical": "Pharma",
        "Pharma": "Pharma",
        "Biotechnology": "Biotech",
        "Biotech": "Biotech",
        "Clinical laboratory": "Clinical",
        "Clinical": "Clinical",
        "Other": "Other",
    }
    out = survey.copy()
    out["org_type_std"] = out["org_type"].map(org_map).fillna("Other")
    weights = mix.set_index("org_type")["raked_weight"].to_dict()
    out["raked_weight"] = out["org_type_std"].map(weights).fillna(1.0)
    return out


def main() -> None:
    survey = pd.read_csv(PROCESSED / "survey_responses_qc.csv")
    tickets = pd.read_csv(PROCESSED / "tickets_qc.csv")
    accounts = pd.read_csv(ACCOUNTS_CSV)

    bias_tickets = ticket_rating_bias(tickets)
    mix = survey_mix_vs_crm(survey, accounts)
    survey_w = attach_survey_weights(survey, mix)

    bias_tickets.to_csv(PROCESSED / "bias_ticket_rating_rates.csv", index=False)
    mix.to_csv(PROCESSED / "bias_survey_vs_crm_mix.csv", index=False)
    survey_w.to_csv(PROCESSED / "survey_responses_weighted.csv", index=False)
    print("Wrote bias check tables")


if __name__ == "__main__":
    main()
