"""Ingest Qualtrics 3-header CSV into a tidy survey response table."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from src.paths import PROCESSED, QUALTRICS_RAW

CSAT_MAP = {
    "Extremely dissatisfied": 1,
    "Very dissatisfied": 1,
    "Somewhat dissatisfied": 2,
    "Dissatisfied": 2,
    "Neither satisfied nor dissatisfied": 3,
    "Somewhat satisfied": 4,
    "Satisfied": 4,
    "Extremely satisfied": 5,
    "Very satisfied": 5,
}

CES_MAP = {
    "Extremely difficult": 1,
    "Somewhat difficult": 2,
    "Neither easy nor difficult": 3,
    "Somewhat easy": 4,
    "Extremely easy": 5,
}

SAT_DIM_MAP = CSAT_MAP


def _snake(name: str) -> str:
    return (
        name.strip()
        .replace(" (in seconds)", "_seconds")
        .replace(" ", "_")
        .replace("-", "_")
        .lower()
    )


def load_qualtrics_export(path: Path = QUALTRICS_RAW) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return (tidy responses, question dictionary)."""
    raw = pd.read_csv(path, header=None, dtype=str, encoding="utf-8-sig")
    if raw.shape[0] < 4:
        raise ValueError(f"Qualtrics export looks empty or incomplete: {path}")

    qids = raw.iloc[0].tolist()
    labels = raw.iloc[1].tolist()
    import_ids = raw.iloc[2].tolist()

    dictionary = pd.DataFrame(
        {
            "column_id": qids,
            "question_label": labels,
            "import_id": [
                _extract_import_id(x) for x in import_ids
            ],
        }
    )

    data = raw.iloc[3:].copy()
    data.columns = [_snake(c) if c else f"col_{i}" for i, c in enumerate(qids)]
    data = data.reset_index(drop=True)
    return data, dictionary


def _extract_import_id(value: str | float | None) -> str | None:
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return None
    text = str(value).strip()
    if not text:
        return None
    try:
        return json.loads(text).get("ImportId")
    except (json.JSONDecodeError, TypeError, AttributeError):
        return text


def tidy_responses(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()

    # Stable account key from response id when embedded data is absent.
    out["account_id"] = out["responseid"].map(
        lambda x: f"A{abs(hash(str(x))) % 400:04d}"
    )

    out["nps"] = pd.to_numeric(out.get("q8_1"), errors="coerce")
    out["csat_label"] = out.get("q9")
    out["csat"] = out["csat_label"].map(CSAT_MAP)
    out["ces_label"] = out.get("q16")
    out["ces"] = out["ces_label"].map(CES_MAP)
    out["org_type"] = out.get("q1")
    out["role"] = out.get("q2")
    out["lab_size"] = out.get("q3")
    out["products_services"] = out.get("q4")
    out["region"] = out.get("q5")
    out["tenure"] = out.get("q6")
    out["channel_used"] = out.get("q13")
    out["resolved_label"] = out.get("q15")
    out["comment"] = out.get("q20").fillna("").astype(str).str.strip()
    out["improve_comment"] = out.get("q21").fillna("").astype(str).str.strip()
    out["went_well_comment"] = out.get("q22").fillna("").astype(str).str.strip()

    out["duration_seconds"] = pd.to_numeric(out.get("duration_seconds"), errors="coerce")
    out["progress"] = pd.to_numeric(out.get("progress"), errors="coerce")
    out["finished"] = (
        out.get("finished").astype(str).str.lower().isin(["true", "1", "yes"])
    )

    # NPS groups
    out["nps_group"] = pd.cut(
        out["nps"],
        bins=[-0.1, 6, 8, 10],
        labels=["detractor", "passive", "promoter"],
    )

    keep = [
        "responseid",
        "account_id",
        "startdate",
        "enddate",
        "recordeddate",
        "status",
        "distributionchannel",
        "progress",
        "duration_seconds",
        "finished",
        "org_type",
        "role",
        "lab_size",
        "products_services",
        "region",
        "tenure",
        "channel_used",
        "resolved_label",
        "nps",
        "nps_group",
        "csat",
        "csat_label",
        "ces",
        "ces_label",
        "comment",
        "improve_comment",
        "went_well_comment",
    ]
    missing = [c for c in keep if c not in out.columns]
    for c in missing:
        out[c] = pd.NA
    return out[keep]


def main() -> None:
    responses, dictionary = load_qualtrics_export()
    tidy = tidy_responses(responses)

    out_responses = PROCESSED / "survey_responses.csv"
    out_dict = PROCESSED / "survey_question_dictionary.csv"
    tidy.to_csv(out_responses, index=False)
    dictionary.to_csv(out_dict, index=False)
    print(f"Wrote {len(tidy)} responses -> {out_responses}")
    print(f"Wrote question dictionary -> {out_dict}")


if __name__ == "__main__":
    main()
