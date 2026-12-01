"""Python CX scorecards: Streamlit app + static Plotly figure exports."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from src.paths import FIGURES, PROCESSED

FIGURES.mkdir(parents=True, exist_ok=True)


def _read(name: str) -> pd.DataFrame:
    path = PROCESSED / name
    if not path.exists():
        return pd.DataFrame()
    return pd.read_csv(path)


def build_figures() -> dict[str, go.Figure]:
    figs: dict[str, go.Figure] = {}

    kpis = _read("mart_cx_kpis.csv")
    if not kpis.empty:
        long = kpis.melt(id_vars=["source"], value_vars=[c for c in ["csat_pct", "nps", "ces", "low_csat_rate", "resolution_rate"] if c in kpis.columns], var_name="metric", value_name="value")
        figs["kpi_overview"] = px.bar(
            long.dropna(subset=["value"]),
            x="metric",
            y="value",
            color="source",
            barmode="group",
            title="CX KPI overview (survey vs tickets)",
        )

    drivers = _read("mart_ticket_drivers.csv")
    if not drivers.empty:
        channel = (
            drivers.groupby("channel", as_index=False)
            .agg(low_csat_rate=("low_csat_rate", "mean"), n_rated=("n_rated", "sum"))
            .sort_values("low_csat_rate", ascending=False)
        )
        figs["low_csat_by_channel"] = px.bar(
            channel,
            x="channel",
            y="low_csat_rate",
            hover_data=["n_rated"],
            title="Low CSAT rate by channel",
        )

    theme = _read("mart_ai_audit.csv")
    if not theme.empty:
        llm = theme[theme["coder"] == "llm_v1"] if "coder" in theme.columns else theme
        figs["theme_volume"] = px.bar(
            llm.sort_values("n", ascending=False),
            x="theme",
            y="n",
            title="Coded theme volume (LLM)",
        )

    survey = _read("mart_survey_by_segment.csv")
    if not survey.empty:
        figs["survey_nps_by_org"] = px.bar(
            survey.groupby("org_type", as_index=False)["nps"].mean().sort_values("nps"),
            x="org_type",
            y="nps",
            title="Survey NPS by organization type",
        )

    risk = _read("mart_low_csat_risk.csv")
    if not risk.empty:
        top = risk.head(25).copy()
        top["ticket_id"] = top["ticket_id"].astype(str)
        figs["at_risk_tickets"] = px.bar(
            top,
            x="risk_score",
            y="ticket_id",
            color="priority",
            orientation="h",
            title="Top open tickets by low-CSAT risk score",
        )

    eval_summary = _read("eval_summary.csv")
    theme_metrics = _read("eval_theme_metrics.csv")
    if not theme_metrics.empty:
        figs["audit_f1"] = px.bar(
            theme_metrics,
            x="theme",
            y="f1",
            title="AI audit: F1 by theme vs golden set",
        )
    if not eval_summary.empty:
        kappa = float(eval_summary.iloc[0]["theme_kappa"])
        figs["audit_kappa"] = go.Figure(
            go.Indicator(
                mode="gauge+number",
                value=kappa,
                title={"text": "Theme Cohen's kappa"},
                gauge={"axis": {"range": [0, 1]}, "threshold": {"value": 0.70, "line": {"color": "red"}}},
            )
        )

    return figs


def export_figures(figs: dict[str, go.Figure]) -> None:
    # Interactive HTML figures (Plotly). Open in a browser or via Streamlit.
    for name, fig in figs.items():
        html = FIGURES / f"{name}.html"
        fig.write_html(str(html), include_plotlyjs="cdn")
        print(f"Wrote {html}")


def run_streamlit() -> None:
    import streamlit as st

    st.set_page_config(page_title="LabCX Intelligence", layout="wide")
    st.title("LabCX Intelligence")
    st.caption("Vireo Lab Supply — CX scorecards from Qualtrics, tickets, and CRM/ERP joins")

    kpis = _read("mart_cx_kpis.csv")
    if not kpis.empty:
        st.subheader("Executive KPIs")
        st.dataframe(kpis, use_container_width=True)

    figs = build_figures()
    for name, fig in figs.items():
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Findings snapshot")
    findings = Path("FINDINGS.md")
    if findings.exists():
        st.markdown(findings.read_text(encoding="utf-8"))


def main() -> None:
    import sys

    # `streamlit run src/dashboard.py` sets this marker in sys.argv[0]/argv.
    if any("streamlit" in str(arg).lower() for arg in sys.argv):
        run_streamlit()
    else:
        figs = build_figures()
        export_figures(figs)


if __name__ == "__main__":
    main()
