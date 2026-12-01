"""Run the whole analysis: python -m src.build"""

from __future__ import annotations

from src import analysis, charts
from src.audit import main as run_audit
from src.code_comments import code_comments
from src.ingest_qualtrics import load_survey
from src.paths import PROCESSED
from src.quality_flags import add_quality_flags


def build() -> None:
    survey = add_quality_flags(load_survey())
    valid = survey[~survey["exclude"]]
    comments = code_comments(valid)

    kpis = analysis.headline_kpis(valid)
    areas = analysis.area_satisfaction(valid)
    drivers = analysis.key_drivers(valid)
    themes = analysis.comment_themes(comments)

    survey.to_csv(PROCESSED / "survey.csv", index=False)
    comments.to_csv(PROCESSED / "comments.csv", index=False)
    kpis.to_csv(PROCESSED / "kpis.csv", header=["value"])
    areas.to_csv(PROCESSED / "area_satisfaction.csv")
    drivers.to_csv(PROCESSED / "key_drivers.csv")
    themes.to_csv(PROCESSED / "comment_themes.csv")

    charts.nps_distribution(valid, kpis)
    charts.area_satisfaction(areas)
    charts.key_drivers(drivers, n=len(valid))
    charts.comment_themes(themes, comments["group"].value_counts())

    flags = survey[["partial", "speeder", "failed_attention_check", "straight_line"]].sum()
    print(f"{len(survey)} responses, {len(valid)} valid. Flags: {flags.to_dict()}")
    print(kpis.round(3).to_string())
    print(f"Tables in {PROCESSED}, charts in {charts.FIGURES}")

    print("Audit hand-check (no AI)")
    run_audit()


if __name__ == "__main__":
    build()
