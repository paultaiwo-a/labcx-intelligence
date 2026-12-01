"""Ingest the Qualtrics 3-header CSV export (choice text) into a tidy response table."""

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

LIKELY_MAP = {
    "Extremely unlikely": 1,
    "Somewhat unlikely": 2,
    "Neither likely nor unlikely": 3,
    "Somewhat likely": 4,
    "Extremely likely": 5,
}

# Q12 grid: "How satisfied are you with each of the following?"
AREA_COLUMNS = {
    "q12_1": "Product quality and reliability",
    "q12_2": "Technical support expertise",
    "q12_3": "Speed of response",
    "q12_4": "Communication and updates",
    "q12_5": "Ordering and delivery",
    "q12_6": "Pricing and value",
    "q12_7": "Website and documentation",
    "q12_8": "Service and repair",
}
AREA_SLUGS = {
    "q12_1": "sat_product",
    "q12_2": "sat_expertise",
    "q12_3": "sat_speed",
    "q12_4": "sat_communication",
    "q12_5": "sat_ordering",
    "q12_6": "sat_pricing",
    "q12_7": "sat_website",
    "q12_8": "sat_service",
}
ATTENTION_COLUMN = "q12_9"  # "For quality control, please select Satisfied"


# Numeric-code exports: decode only scales whose direction is verified against
# the 0-10 recommend score (each rises or falls steadily with it) and, for the
# Q12 grid, the attention check item whose correct answer is code 4 = Satisfied.
_SAT5 = ["Extremely dissatisfied", "Somewhat dissatisfied", "Neither satisfied nor dissatisfied",
         "Somewhat satisfied", "Extremely satisfied"]
_GRID = ["Very dissatisfied", "Dissatisfied", "Neither satisfied nor dissatisfied", "Satisfied",
         "Very satisfied", "Not applicable"]
VERIFIED_CODES = {
    "q9": _SAT5,
    "q19": _SAT5,
    "q10": list(LIKELY_MAP),
    "q11": ["Definitely not", "Probably not", "Might or might not", "Probably yes", "Definitely yes"],
    "q16": list(CES_MAP),
    **{f"q12_{i}": _GRID for i in range(1, 10)},
}
# Unordered or ambiguous questions cannot be decoded from codes alone.
UNDECODED = ["q1", "q2", "q3", "q4", "q5", "q6", "q13", "q14", "q15", "q17", "q18", "q23"]


def is_numeric_export(df: pd.DataFrame) -> bool:
    q9 = df.get("q9")
    return q9 is not None and q9.dropna().astype(str).str.fullmatch(r"\d+(\.0)?").mean() > 0.9


def decode_numeric_export(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    for col, labels in VERIFIED_CODES.items():
        if col in out:
            codes = pd.to_numeric(out[col], errors="coerce")
            out[col] = codes.map(lambda c: labels[int(c) - 1] if pd.notna(c) and 1 <= c <= len(labels) else pd.NA)
    for col in UNDECODED:
        if col in out:
            out[col] = pd.NA
    print(
        "Numeric-code export: decoded verified rating scales; left blank "
        f"{', '.join(c.upper() for c in UNDECODED)}. Export with 'Use choice text' to include them."
    )
    return out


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


def _text(df: pd.DataFrame, col: str) -> pd.Series:
    if col not in df.columns:
        return pd.Series(pd.NA, index=df.index, dtype="object")
    return df[col].where(df[col].notna() & (df[col].astype(str).str.strip() != ""))


def tidy_responses(df: pd.DataFrame) -> pd.DataFrame:
    out = pd.DataFrame(index=df.index)
    out["responseid"] = _text(df, "responseid")
    if out["responseid"].isna().any():
        # Some exports leave ResponseId blank; fall back to a stable row number.
        fallback = pd.Series([f"row_{i + 1:05d}" for i in range(len(df))], index=df.index)
        out["responseid"] = out["responseid"].fillna(fallback)
    out["account_id"] = _text(df, "externalreference")
    for col in ["startdate", "enddate", "recordeddate"]:
        out[col] = _text(df, col)
    out["duration_seconds"] = pd.to_numeric(_text(df, "duration_seconds"), errors="coerce")
    out["progress"] = pd.to_numeric(_text(df, "progress"), errors="coerce")
    out["finished"] = _text(df, "finished").astype(str).str.lower().isin(["true", "1", "yes"])

    # Profile
    out["org_type"] = _text(df, "q1")
    out["role"] = _text(df, "q2")
    out["lab_size"] = _text(df, "q3")
    out["products_services"] = _text(df, "q4")
    out["region"] = _text(df, "q5")
    out["tenure"] = _text(df, "q6")

    # Relationship measures
    out["nps"] = pd.to_numeric(_text(df, "q8_1"), errors="coerce")
    out["nps_group"] = pd.cut(
        out["nps"], bins=[-0.1, 6, 8, 10], labels=["detractor", "passive", "promoter"]
    )
    out["csat_label"] = _text(df, "q9")
    out["csat"] = out["csat_label"].map(CSAT_MAP)
    out["buy_again_label"] = _text(df, "q10")
    out["buy_again"] = out["buy_again_label"].map(LIKELY_MAP)
    out["considering_others"] = _text(df, "q11")

    # Satisfaction by area (1-5; "Not applicable" -> missing)
    for col, slug in AREA_SLUGS.items():
        out[slug] = _text(df, col).map(CSAT_MAP)
    out["attention_check"] = _text(df, ATTENTION_COLUMN)

    # Most recent interaction
    out["channel_used"] = _text(df, "q13")
    out["interaction_topic"] = _text(df, "q14")
    out["resolved_label"] = _text(df, "q15")
    out["ces_label"] = _text(df, "q16")
    out["ces"] = out["ces_label"].map(CES_MAP)

    # Website
    out["web_task_done"] = _text(df, "q17")
    out["web_blockers"] = _text(df, "q18")
    out["web_sat_label"] = _text(df, "q19")
    out["web_sat"] = out["web_sat_label"].map(CSAT_MAP)

    # Open text
    out["improve_comment"] = _text(df, "q20").fillna("").astype(str).str.strip()
    out["nine_ten_comment"] = _text(df, "q21").fillna("").astype(str).str.strip()
    out["value_comment"] = _text(df, "q22").fillna("").astype(str).str.strip()
    out["followup_ok"] = _text(df, "q23")
    return out.reset_index(drop=True)


def check_labels(tidy: pd.DataFrame) -> None:
    """Fail loudly if the export holds numeric codes instead of choice text."""
    unmapped = tidy["csat_label"].notna() & tidy["csat"].isna()
    if unmapped.mean() > 0.5:
        sample = tidy.loc[unmapped, "csat_label"].head(3).tolist()
        raise ValueError(
            "Overall satisfaction (Q9) did not match the expected answer text "
            f"(saw {sample}). Re-export from Qualtrics with 'Use choice text'."
        )


def main() -> None:
    responses, dictionary = load_qualtrics_export()
    if is_numeric_export(responses):
        responses = decode_numeric_export(responses)
    tidy = tidy_responses(responses)
    check_labels(tidy)

    out_responses = PROCESSED / "survey_responses.csv"
    out_dict = PROCESSED / "survey_question_dictionary.csv"
    tidy.to_csv(out_responses, index=False)
    dictionary.to_csv(out_dict, index=False)
    print(f"Wrote {len(tidy)} responses -> {out_responses}")
    print(f"Wrote question dictionary -> {out_dict}")


if __name__ == "__main__":
    main()
