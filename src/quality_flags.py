"""Flag data-quality issues in survey responses and tickets (never delete rows)."""

from __future__ import annotations

import pandas as pd

from src.paths import PROCESSED


def flag_survey(survey: pd.DataFrame) -> pd.DataFrame:
    flags = []
    duration = pd.to_numeric(survey["duration_seconds"], errors="coerce")
    positive = duration[duration > 0]
    median = positive.median() if len(positive) else pd.NA
    # Qualtrics test exports often have 0s duration; those are noted, not treated as speeders.
    speeder_cut = float(median / 3.0) if pd.notna(median) else 30.0
    speeder_cut = max(speeder_cut, 15.0)

    # Straight-lining: identical repeated open-text answers.
    for _, row in survey.iterrows():
        rid = row["responseid"]
        reasons = []
        dur = row.get("duration_seconds")
        if pd.notna(dur) and float(dur) == 0:
            reasons.append("missing_duration")
        elif pd.notna(dur) and 0 < float(dur) < speeder_cut:
            reasons.append("speeder")
        if not bool(row.get("finished")) or (
            pd.notna(row.get("progress")) and float(row["progress"]) < 100
        ):
            reasons.append("partial")
        comments = [
            str(row.get("comment") or "").strip().lower(),
            str(row.get("improve_comment") or "").strip().lower(),
            str(row.get("went_well_comment") or "").strip().lower(),
        ]
        nonempty = [c for c in comments if c]
        if len(nonempty) >= 2 and len(set(nonempty)) == 1:
            reasons.append("straight_liner_text")
        for reason in reasons:
            flags.append({"responseid": rid, "source": "survey", "reason": reason})

    # Duplicate account + calendar day
    tmp = survey.copy()
    tmp["response_day"] = pd.to_datetime(tmp["recordeddate"], errors="coerce").dt.date
    dup_mask = tmp.duplicated(subset=["account_id", "response_day"], keep="first")
    for rid in tmp.loc[dup_mask, "responseid"]:
        flags.append({"responseid": rid, "source": "survey", "reason": "duplicate_account_day"})

    flag_df = pd.DataFrame(flags)
    if flag_df.empty:
        flag_df = pd.DataFrame(columns=["responseid", "source", "reason"])

    # Exclude only hard quality failures from KPI denominators.
    exclude_reasons = {"speeder", "partial", "straight_liner_text", "duplicate_account_day"}
    exclude_ids = set(
        flag_df.loc[flag_df["reason"].isin(exclude_reasons), "responseid"]
    )

    survey_out = survey.copy()
    survey_out["exclude_from_metrics"] = survey_out["responseid"].isin(exclude_ids)
    if flag_df.empty:
        survey_out["exclude_reasons"] = pd.NA
    else:
        reason_map = (
            flag_df.groupby("responseid")["reason"]
            .apply(lambda s: "|".join(sorted(set(s))))
            .to_dict()
        )
        survey_out["exclude_reasons"] = survey_out["responseid"].map(reason_map)
    return survey_out, flag_df


def flag_tickets(tickets: pd.DataFrame) -> pd.DataFrame:
    flags = []
    for _, row in tickets.iterrows():
        tid = row["ticket_id"]
        reasons = []
        if pd.notna(row.get("resolved_at")) and pd.notna(row.get("opened_at")):
            if pd.Timestamp(row["resolved_at"]) < pd.Timestamp(row["opened_at"]):
                reasons.append("resolved_before_opened")
        csat = row.get("csat")
        if pd.notna(csat) and (float(csat) < 1 or float(csat) > 5):
            reasons.append("csat_out_of_range")
        fr = row.get("first_response_min")
        if pd.notna(fr) and float(fr) < 0:
            reasons.append("negative_response_time")
        for reason in reasons:
            flags.append({"ticket_id": tid, "source": "tickets", "reason": reason})
    flag_df = pd.DataFrame(flags)
    if flag_df.empty:
        flag_df = pd.DataFrame(columns=["ticket_id", "source", "reason"])
    out = tickets.copy()
    bad = set(flag_df["ticket_id"]) if not flag_df.empty else set()
    out["quality_flag"] = out["ticket_id"].isin(bad)
    if flag_df.empty:
        out["quality_reasons"] = pd.NA
    else:
        reason_map = (
            flag_df.groupby("ticket_id")["reason"]
            .apply(lambda s: "|".join(sorted(set(s))))
            .to_dict()
        )
        out["quality_reasons"] = out["ticket_id"].map(reason_map)
    return out, flag_df


def main() -> None:
    survey = pd.read_csv(PROCESSED / "survey_responses.csv")
    tickets = pd.read_csv(PROCESSED / "tickets.csv")

    survey_q, survey_flags = flag_survey(survey)
    tickets_q, ticket_flags = flag_tickets(tickets)

    survey_q.to_csv(PROCESSED / "survey_responses_qc.csv", index=False)
    tickets_q.to_csv(PROCESSED / "tickets_qc.csv", index=False)
    survey_flags.to_csv(PROCESSED / "survey_quality_flags.csv", index=False)
    ticket_flags.to_csv(PROCESSED / "ticket_quality_flags.csv", index=False)

    print(
        f"Survey flags: {len(survey_flags)} on {survey_q['exclude_from_metrics'].sum()} responses"
    )
    print(f"Ticket flags: {len(ticket_flags)}")


if __name__ == "__main__":
    main()
