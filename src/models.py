"""Diagnostic and predictive CX models: drivers, low-CSAT risk, account segments."""

from __future__ import annotations

import json

import numpy as np
import pandas as pd
import statsmodels.api as sm
from sklearn.cluster import KMeans
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score, precision_score, recall_score, roc_auc_score, silhouette_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from src.paths import PROCESSED


def driver_model(tickets: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    df = tickets.dropna(subset=["csat"]).copy()
    df["low_csat"] = (df["csat"] <= 2).astype(int)
    df["response_time_band"] = pd.cut(
        df["first_response_min"],
        bins=[-0.1, 60, 240, 1440, 10_000],
        labels=["<1h", "1-4h", "4-24h", "24h+"],
    )
    # Descriptive rates
    rate_tables = []
    for col in ["channel", "priority", "response_time_band"]:
        g = (
            df.groupby(col, observed=False)
            .agg(n=("low_csat", "size"), low_csat_rate=("low_csat", "mean"), avg_csat=("csat", "mean"))
            .reset_index()
            .rename(columns={col: "level"})
        )
        g.insert(0, "dimension", col)
        rate_tables.append(g)
    rates = pd.concat(rate_tables, ignore_index=True)

    # Regularized logistic regression (stable on dummy-coded CX factors)
    X = pd.get_dummies(df[["channel", "priority", "response_time_band"]], drop_first=True)
    X = X.astype(float)
    y = df["low_csat"].astype(int)
    clf = LogisticRegression(max_iter=1000, class_weight="balanced")
    clf.fit(X, y)
    coefs = clf.coef_.ravel()
    or_table = pd.DataFrame(
        {
            "term": X.columns,
            "coef": coefs,
            "odds_ratio": np.exp(coefs),
        }
    ).sort_values("odds_ratio", ascending=False)
    # Optional statsmodels CIs when the design is full rank
    try:
        X_sm = sm.add_constant(X, has_constant="add")
        model = sm.Logit(y, X_sm).fit(disp=False, maxiter=100)
        conf = model.conf_int()
        sm_table = pd.DataFrame(
            {
                "term": model.params.index,
                "coef_sm": model.params.values,
                "ci_low": np.exp(conf[0].values),
                "ci_high": np.exp(conf[1].values),
                "pvalue": model.pvalues.values,
            }
        )
        or_table = or_table.merge(sm_table, on="term", how="left")
    except Exception:
        pass
    return rates, or_table


def risk_model(tickets: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    df = tickets.dropna(subset=["csat"]).copy()
    df["low_csat"] = (df["csat"] <= 2).astype(int)
    df["opened_at"] = pd.to_datetime(df["opened_at"], errors="coerce")
    df = df.sort_values("opened_at")

    features = ["channel", "priority", "queue", "first_response_min"]
    X = df[features]
    y = df["low_csat"]

    # Time-based split: first 70% train
    cut = int(len(df) * 0.7)
    X_train, X_test = X.iloc[:cut], X.iloc[cut:]
    y_train, y_test = y.iloc[:cut], y.iloc[cut:]

    pre = ColumnTransformer(
        [
            ("cat", OneHotEncoder(handle_unknown="ignore"), ["channel", "priority", "queue"]),
            ("num", StandardScaler(), ["first_response_min"]),
        ]
    )
    clf = Pipeline(
        [
            ("pre", pre),
            ("model", LogisticRegression(max_iter=1000, class_weight="balanced")),
        ]
    )
    clf.fit(X_train, y_train)
    proba = clf.predict_proba(X_test)[:, 1]
    pred = (proba >= 0.5).astype(int)
    baseline_pred = np.zeros_like(pred)  # majority class often non-low-csat

    metrics = {
        "precision": float(precision_score(y_test, pred, zero_division=0)),
        "recall": float(recall_score(y_test, pred, zero_division=0)),
        "f1": float(f1_score(y_test, pred, zero_division=0)),
        "roc_auc": float(roc_auc_score(y_test, proba)) if y_test.nunique() > 1 else None,
        "baseline_majority_f1": float(f1_score(y_test, baseline_pred, zero_division=0)),
        "n_train": int(len(X_train)),
        "n_test": int(len(X_test)),
    }

    # Score currently open tickets (creation-time fields only)
    open_tickets = tickets[~tickets["is_resolved"].astype(bool)].copy()
    if open_tickets.empty:
        open_tickets = tickets.tail(50).copy()
    open_scores = open_tickets.copy()
    open_scores["risk_score"] = clf.predict_proba(open_scores[features])[:, 1]
    open_scores = open_scores.sort_values("risk_score", ascending=False)
    keep = [
        "ticket_id",
        "account_id",
        "opened_at",
        "channel",
        "priority",
        "queue",
        "subject",
        "first_response_min",
        "risk_score",
    ]
    return open_scores[keep], metrics


def segment_accounts(ops: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    feats = [
        "annual_contract_value",
        "ticket_volume",
        "low_csat_rate",
        "median_first_response_min",
        "order_value_cad",
    ]
    data = ops.copy()
    for c in feats:
        data[c] = pd.to_numeric(data[c], errors="coerce").fillna(0)
    X = StandardScaler().fit_transform(data[feats])

    best_k, best_score = 3, -1.0
    for k in range(2, 7):
        km = KMeans(n_clusters=k, random_state=42, n_init=10)
        labels = km.fit_predict(X)
        score = silhouette_score(X, labels) if len(set(labels)) > 1 else -1
        if score > best_score:
            best_k, best_score = k, score

    km = KMeans(n_clusters=best_k, random_state=42, n_init=10)
    data["segment_cluster"] = km.fit_predict(X)
    profiles = (
        data.groupby("segment_cluster")[feats]
        .mean()
        .reset_index()
    )
    profiles["n_accounts"] = data.groupby("segment_cluster").size().values
    profiles["silhouette_best_k"] = best_k
    profiles["silhouette_score"] = best_score

    # One-line names
    def name_row(r: pd.Series) -> str:
        if r["low_csat_rate"] > profiles["low_csat_rate"].median() and r["ticket_volume"] > profiles["ticket_volume"].median():
            return "High-touch at-risk"
        if r["annual_contract_value"] > profiles["annual_contract_value"].median():
            return "High-value stable"
        if r["order_value_cad"] > profiles["order_value_cad"].median():
            return "Order-heavy growth"
        return "Low-activity"

    profiles["segment_name"] = profiles.apply(name_row, axis=1)
    return data[["account_id", "segment_cluster"]], profiles


def main() -> None:
    tickets = pd.read_csv(PROCESSED / "mart_fact_ticket.csv") if (PROCESSED / "mart_fact_ticket.csv").exists() else pd.read_csv(PROCESSED / "fact_ticket.csv")
    # run_sql exports fact_ticket.csv
    if "is_resolved" not in tickets.columns and "resolved_at" in tickets.columns:
        tickets["is_resolved"] = tickets["resolved_at"].notna()

    rates, odds = driver_model(tickets)
    risk_scores, risk_metrics = risk_model(tickets)

    ops = pd.read_csv(PROCESSED / "mart_account_ops.csv")
    segments, profiles = segment_accounts(ops)
    ops_seg = ops.merge(segments, on="account_id", how="left")

    rates.to_csv(PROCESSED / "model_driver_rates.csv", index=False)
    odds.to_csv(PROCESSED / "model_driver_odds_ratios.csv", index=False)
    risk_scores.to_csv(PROCESSED / "mart_low_csat_risk.csv", index=False)
    (PROCESSED / "model_risk_metrics.json").write_text(json.dumps(risk_metrics, indent=2), encoding="utf-8")
    ops_seg.to_csv(PROCESSED / "dim_account_segmented.csv", index=False)
    profiles.to_csv(PROCESSED / "model_segment_profiles.csv", index=False)
    print("Wrote driver, risk, and segment model outputs")


if __name__ == "__main__":
    main()
