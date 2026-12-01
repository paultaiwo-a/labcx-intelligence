"""No-AI hand-check: print KPI counts, write Excel extract, score blind labels if present."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.paths import PROCESSED, ROOT

HAND_CHECK = ROOT / "data" / "hand_check"
EXCEL_CHECK = HAND_CHECK / "excel_check_survey.csv"
COMMENTS_TO_LABEL = HAND_CHECK / "comments_to_label.csv"


def _col_letter(n: int) -> str:
    out = ""
    while n:
        n, r = divmod(n - 1, 26)
        out = chr(65 + r) + out
    return out


def load_survey() -> pd.DataFrame:
    path = PROCESSED / "survey.csv"
    if not path.exists():
        raise SystemExit(f"Missing {path}. Run: python -m src.build")
    return pd.read_csv(path)


def nps_counts(df: pd.DataFrame) -> dict:
    valid = df[~df["exclude"].astype(bool)].copy()
    nps = pd.to_numeric(valid["nps"], errors="coerce")
    valid_n = int(len(valid))
    promoters = int((nps >= 9).sum())
    passives = int(nps.between(7, 8).sum())
    detractors = int((nps <= 6).sum())
    score = round((promoters - detractors) / valid_n * 100, 1) if valid_n else None
    return {
        "raw_n": int(len(df)),
        "valid_n": valid_n,
        "excluded_n": int(len(df) - valid_n),
        "promoters": promoters,
        "passives": passives,
        "detractors": detractors,
        "nps": score,
    }


def csat_decode_proof(df: pd.DataFrame) -> pd.DataFrame:
    valid = df[~df["exclude"].astype(bool)]
    return (
        valid.groupby("csat")["nps"]
        .agg(mean_nps="mean", n="count")
        .round(2)
        .reset_index()
        .sort_values("csat")
    )


def write_excel_check(df: pd.DataFrame) -> Path:
    HAND_CHECK.mkdir(parents=True, exist_ok=True)
    cols = [
        "response_id",
        "nps",
        "csat",
        "exclude",
        "improve_comment",
        "value_comment",
        "nine_ten_comment",
    ]
    df[cols].to_csv(EXCEL_CHECK, index=False)
    return EXCEL_CHECK


def write_comments_to_label(n: int = 100) -> Path:
    HAND_CHECK.mkdir(parents=True, exist_ok=True)
    if COMMENTS_TO_LABEL.exists():
        existing = pd.read_csv(COMMENTS_TO_LABEL)
        if existing["human_theme"].fillna("").astype(str).str.strip().ne("").any():
            return COMMENTS_TO_LABEL

    comments_path = PROCESSED / "comments.csv"
    if not comments_path.exists():
        raise SystemExit(f"Missing {comments_path}. Run: python -m src.build")
    comments = pd.read_csv(comments_path)
    sample = comments.sample(n=min(n, len(comments)), random_state=42)
    out = pd.DataFrame(
        {
            "response_id": sample["response_id"].values,
            "group": sample["group"].values,
            "text": sample["text"].values,
            "human_theme": "",
        }
    )
    out.to_csv(COMMENTS_TO_LABEL, index=False)
    return COMMENTS_TO_LABEL


def score_hand_labels() -> dict:
    if not COMMENTS_TO_LABEL.exists():
        return {"status": "pending", "n_labeled": 0}
    hand = pd.read_csv(COMMENTS_TO_LABEL)
    n_labeled = int(hand["human_theme"].fillna("").astype(str).str.strip().ne("").sum())
    if n_labeled == 0:
        return {"status": "pending", "n_labeled": 0, "n_total": len(hand)}

    coded = pd.read_csv(PROCESSED / "comments.csv")
    merged = hand.merge(
        coded[["response_id", "group", "text", "theme"]],
        on=["response_id", "group", "text"],
        how="left",
    )
    merged = merged[merged["human_theme"].fillna("").astype(str).str.strip() != ""]
    agree = (
        merged["human_theme"].astype(str).str.strip()
        == merged["theme"].astype(str).str.strip()
    ).mean()
    return {
        "status": "scored",
        "n_labeled": int(len(merged)),
        "n_total": int(len(hand)),
        "agreement_with_keyword_rules": round(float(agree), 3),
    }


def print_excel_recipe(path: Path) -> None:
    header = pd.read_csv(path, nrows=0).columns.tolist()
    idx = {c: i + 1 for i, c in enumerate(header)}
    nps_col = _col_letter(idx["nps"])
    excl_col = _col_letter(idx["exclude"])
    helper = _col_letter(len(header) + 1)
    print("Excel hand-check (open excel_check_survey.csv):")
    print(f"  Helper {helper}2: =IF({excl_col}2=FALSE,1,0)   then fill down")
    print(f"  Valid n:      =SUM({helper}:{helper})")
    print(f"  Promoters:    =COUNTIFS({helper}:{helper},1,{nps_col}:{nps_col},\">=9\")")
    print(f"  Detractors:   =COUNTIFS({helper}:{helper},1,{nps_col}:{nps_col},\"<=6\")")
    print("  NPS:          =(promoters-detractors)/valid_n*100")


def main() -> None:
    df = load_survey()
    counts = nps_counts(df)
    proof = csat_decode_proof(df)
    excel_path = write_excel_check(df)
    comments_path = write_comments_to_label()
    hand = score_hand_labels()

    print("Hand-check counts (no AI):")
    for k, v in counts.items():
        print(f"  {k}: {v}")
    print("CSAT decode proof (mean recommend score by CSAT):")
    print(proof.to_string(index=False))
    print(f"Excel extract -> {excel_path}")
    print_excel_recipe(excel_path)
    print(f"Blind labels  -> {comments_path}")
    if hand.get("status") == "pending":
        print(
            f"Comment agreement: pending ({hand.get('n_labeled', 0)} labeled). "
            "Fill human_theme using docs/codebook.md"
        )
    else:
        print(
            f"Comment agreement: {hand['agreement_with_keyword_rules']} "
            f"on {hand['n_labeled']}/{hand['n_total']} (vs keyword rules)"
        )


if __name__ == "__main__":
    main()
