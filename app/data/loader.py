"""
app/data/loader.py: reads the harmonised fact table and exposes
helper functions for the dashboard.

Copyright (c) 2026 Noble Chidera Onyema. All Rights Reserved.
"""

from pathlib import Path
from datetime import datetime
import pandas as pd
import streamlit as st


PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
PARQUET_PATH = PROJECT_ROOT / "data" / "processed" / "adhd_atlas_fact.parquet"


INK         = "#1A1A1A"
INK_DIM     = "#555555"
GRID        = "#E5E5E0"
NAVY        = "#1F4E79"

PLOTLY_FONT = dict(
    family='-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif',
    color=INK,
    size=12,
)


def plotly_axis_style(title_text: str = "", tickformat: str = None) -> dict:
    style = dict(
        title=dict(text=title_text, font=dict(color=INK, size=13)),
        tickfont=dict(color=INK_DIM, size=11),
        showgrid=False,
        gridcolor=GRID,
        zeroline=False,
        linecolor=GRID,
    )
    if tickformat is not None:
        style["tickformat"] = tickformat
    return style


# Share of England's child population by ethnic group (Census 2021), as given
# in the final row of Table 12 (page 108) of the Children's Commissioner's
# October 2024 report, so the comparison uses the report's own denominators.
CENSUS_2021_CHILD_SHARES = {
    "white": 73.0,
    "asian": 12.0,
    "black": 6.0,
    "mixed": 7.0,
    "other": 3.0,
}


# Community paediatrics waiting list, December 2025: people who may be waiting
# for an ADHD assessment in community health services (CHS SitRep). Source:
# NHS England, ADHD Management Information, February 2026 release, Table 7.
# Community paediatrics is a proxy: it includes other activity and no adults.
CHS_COMMUNITY_PAEDIATRICS_DEC_2025 = 172_677


WAITING_BAND_MAP = {
    "ADHD003a": "Up to 13 weeks",
    "ADHD003b": "13 to 52 weeks",
    "ADHD003c": "52 to 104 weeks",
    "ADHD003d": "104 weeks or more",
}
WAITING_BAND_ORDER = ["Up to 13 weeks", "13 to 52 weeks", "52 to 104 weeks", "104 weeks or more"]
WAITING_BAND_COLOURS = {
    "Up to 13 weeks":    "#2E7D32",
    "13 to 52 weeks":    "#FBC02D",
    "52 to 104 weeks":   "#EF6C00",
    "104 weeks or more": "#C62828",
}


AGE_BAND_ORDER = [
    "People aged 0 to 4",
    "People aged 5 to 17",
    "People aged 18 to 24",
    "People aged 25+",
    "People aged Unknown",
]


@st.cache_data(ttl=3600)
def load_fact_table() -> pd.DataFrame:
    if not PARQUET_PATH.exists():
        raise FileNotFoundError(
            f"adhd_atlas_fact.parquet not found at {PARQUET_PATH}. "
            "Run notebooks/06_harmonisation_duckdb.ipynb to generate it."
        )
    return pd.read_parquet(PARQUET_PATH)


# --- Data freshness ---

@st.cache_data(ttl=3600)
def data_freshness() -> dict:
    df = load_fact_table()
    sources_latest = {}
    for src in ["mi_adhd", "opensafely", "cco", "commons_library"]:
        sub = df[df["source"] == src]
        if not sub.empty:
            sources_latest[src] = sub["date_start"].max()
    parquet_mtime = datetime.fromtimestamp(PARQUET_PATH.stat().st_mtime)
    return {"sources_latest": sources_latest, "parquet_built": parquet_mtime}


# --- KPI computations ---

@st.cache_data(ttl=3600)
def kpi_open_referrals() -> dict:
    df = load_fact_table()
    mask = (
        (df["source"] == "mi_adhd")
        & (df["measure_code"] == "ADHD003")
        & (df["age_band_raw"].notna())
    )
    latest = df.loc[mask, "date_start"].max()
    total = df.loc[mask & (df["date_start"] == latest), "value"].sum()
    return {"value": int(total), "date": latest}


@st.cache_data(ttl=3600)
def kpi_total_waiting_list() -> dict:
    """Open referrals in mental health services plus the community paediatrics
    list, England, December 2025. NHS England publishes the same total
    (up to 735,157) in the February 2026 MI-ADHD release."""
    mhsds = kpi_open_referrals()
    return {
        "value": mhsds["value"] + CHS_COMMUNITY_PAEDIATRICS_DEC_2025,
        "mhsds": mhsds["value"],
        "chs": CHS_COMMUNITY_PAEDIATRICS_DEC_2025,
        "date": mhsds["date"],
    }


@st.cache_data(ttl=3600)
def kpi_share_104_weeks() -> dict:
    df = load_fact_table()
    mask_total = (
        (df["source"] == "mi_adhd")
        & (df["measure_code"] == "ADHD003")
        & (df["age_band_raw"].notna())
    )
    latest = df.loc[mask_total, "date_start"].max()
    total = df.loc[mask_total & (df["date_start"] == latest), "value"].sum()

    band = df.loc[
        (df["source"] == "mi_adhd")
        & (df["measure_code"] == "ADHD003d")
        & (df["date_start"] == latest)
        & (df["age_band_raw"].notna()),
        "value"
    ].sum()

    share = band / total if total > 0 else 0

    shares = chart_data_share_by_band()
    band_104 = shares[shares["band"] == WAITING_BAND_MAP["ADHD003d"]].sort_values("date_start")
    first = band_104.iloc[0]
    return {
        "value": share,
        "date": latest,
        "first_value": float(first["share"]),
        "first_date": first["date_start"],
    }


@st.cache_data(ttl=3600)
def kpi_female_diagnosis_growth() -> dict:
    df = load_fact_table()
    sub = df.loc[
        (df["source"] == "opensafely")
        & (df["measure_code"] == "ADHD_recorded_prevalence")
        & (df["sex"] == "female")
    ].copy()

    sub["num"] = sub["value"] / 100.0 * sub["denominator"]
    annual = (
        sub.groupby("date_start", as_index=False)
           .agg(numerator=("num", "sum"), denominator=("denominator", "sum"))
    )
    annual["rate_pct"] = annual["numerator"] / annual["denominator"] * 100
    annual = annual.sort_values("date_start")

    if len(annual) < 2:
        return {"multiplier": None}

    first = annual.iloc[0]
    last = annual.iloc[-1]
    return {
        "multiplier": last["rate_pct"] / first["rate_pct"] if first["rate_pct"] > 0 else None,
        "first_rate_pct": float(first["rate_pct"]),
        "last_rate_pct": float(last["rate_pct"]),
        "first_date": first["date_start"],
        "last_date": last["date_start"],
    }


@st.cache_data(ttl=3600)
def kpi_asian_underrepresentation() -> dict:
    df = load_fact_table()
    row = df.loc[
        (df["source"] == "cco")
        & (df["measure_code"] == "ADHD_referral_share_by_ethnicity")
        & (df["ethnicity_coarse"] == "asian"),
        "value"
    ]
    if row.empty:
        return {"ratio": None}

    referral_share = float(row.iloc[0])
    census_share = CENSUS_2021_CHILD_SHARES["asian"]
    return {
        "ratio": census_share / referral_share,
        "referral_share_pct": referral_share,
        "census_share_pct": census_share,
    }


# --- Chart data ---

@st.cache_data(ttl=3600)
def chart_data_open_referrals_by_band() -> pd.DataFrame:
    df = load_fact_table()
    sub = df.loc[
        (df["source"] == "mi_adhd")
        & (df["measure_code"].isin(WAITING_BAND_MAP.keys()))
        & (df["age_band_raw"].notna())
    ]
    out = (
        sub.groupby(["date_start", "measure_code"], as_index=False)
           .agg(value=("value", "sum"))
    )
    out["band"] = out["measure_code"].map(WAITING_BAND_MAP)
    return out


@st.cache_data(ttl=3600)
def chart_data_share_by_band() -> pd.DataFrame:
    raw = chart_data_open_referrals_by_band()
    totals = (
        raw.groupby("date_start", as_index=False)["value"].sum()
           .rename(columns={"value": "total"})
    )
    out = raw.merge(totals, on="date_start")
    out["share"] = out["value"] / out["total"]
    return out


@st.cache_data(ttl=3600)
def chart_data_inflow_outflow() -> pd.DataFrame:
    df = load_fact_table()
    sub = df.loc[
        (df["source"] == "mi_adhd")
        & (df["measure_code"].isin(["ADHD006", "ADHD007"]))
        & (df["age_band_raw"].notna())
    ]
    out = (
        sub.groupby(["date_start", "measure_code"], as_index=False)
           .agg(value=("value", "sum"))
    )
    out["flow"] = out["measure_code"].map({
        "ADHD007": "New referrals received (inflow)",
        "ADHD006": "Referrals closed (outflow)",
    })
    return out


@st.cache_data(ttl=3600)
def chart_data_stock_vs_flow() -> pd.DataFrame:
    df = load_fact_table()

    stock = (
        df.loc[
            (df["source"] == "mi_adhd")
            & (df["measure_code"] == "ADHD003")
            & (df["age_band_raw"].notna())
        ]
        .groupby("date_start", as_index=False)["value"]
        .sum()
        .rename(columns={"value": "open_list"})
    )
    stock["observed_change"] = stock["open_list"].diff()

    flow = (
        df.loc[
            (df["source"] == "mi_adhd")
            & (df["measure_code"].isin(["ADHD006", "ADHD007"]))
            & (df["age_band_raw"].notna())
        ]
        .groupby(["date_start", "measure_code"], as_index=False)["value"]
        .sum()
    )
    flow_pivot = flow.pivot(index="date_start", columns="measure_code", values="value").reset_index()
    flow_pivot["net_flow"] = flow_pivot.get("ADHD007", 0) - flow_pivot.get("ADHD006", 0)

    out = stock.merge(flow_pivot[["date_start", "net_flow"]], on="date_start", how="left")
    return out


@st.cache_data(ttl=3600)
def chart_data_age_distribution() -> pd.DataFrame:
    df = load_fact_table()
    mask = (
        (df["source"] == "mi_adhd")
        & (df["measure_code"] == "ADHD003")
        & (df["age_band_raw"].notna())
    )
    latest = df.loc[mask, "date_start"].max()
    sub = df.loc[
        mask & (df["date_start"] == latest),
        ["age_band_raw", "value", "date_start"]
    ].copy()
    sub["age_band_raw"] = pd.Categorical(sub["age_band_raw"], categories=AGE_BAND_ORDER, ordered=True)
    sub = sub.sort_values("age_band_raw")
    total = sub["value"].sum()
    sub["share"] = sub["value"] / total if total > 0 else 0
    sub["age_band_short"] = sub["age_band_raw"].astype(str).str.replace("People aged ", "", regex=False)
    return sub


@st.cache_data(ttl=3600)
def chart_data_ethnicity_distribution() -> pd.DataFrame:
    df = load_fact_table()
    mask = (
        (df["source"] == "mi_adhd")
        & (df["measure_code"] == "ADHD003")
        & (df["ethnicity_raw"].notna())
    )
    latest = df.loc[mask, "date_start"].max()
    # MI-ADHD publishes two separate "UNKNOWN" rows (different source codes),
    # so rows are summed by label; otherwise the chart draws two overlapping
    # bars for one category.
    sub = (
        df.loc[mask & (df["date_start"] == latest), ["ethnicity_raw", "value", "date_start"]]
        .groupby(["ethnicity_raw", "date_start"], as_index=False)["value"].sum()
    )
    sub = sub.sort_values("value", ascending=True)
    total = sub["value"].sum()
    sub["share"] = sub["value"] / total if total > 0 else 0
    return sub


@st.cache_data(ttl=3600)
def chart_data_ethnicity_disparity() -> pd.DataFrame:
    df = load_fact_table()
    cco = df.loc[
        (df["source"] == "cco")
        & (df["measure_code"] == "ADHD_referral_share_by_ethnicity")
    ].copy()

    rows = []
    for _, r in cco.iterrows():
        coarse = r["ethnicity_coarse"]
        if coarse == "unknown" or coarse not in CENSUS_2021_CHILD_SHARES:
            continue
        rows.append({
            "ethnicity":               r["ethnicity_raw"],
            "ethnicity_coarse":        coarse,
            "adhd_diagnosis_share":    float(r["value"]),
            "child_population_share":  CENSUS_2021_CHILD_SHARES[coarse],
        })

    out = pd.DataFrame(rows)
    out["under_rep_ratio"] = out["child_population_share"] / out["adhd_diagnosis_share"]
    out = out.sort_values("under_rep_ratio", ascending=False).reset_index(drop=True)
    return out


@st.cache_data(ttl=3600)
def chart_data_diagnosis_prevalence_by_sex() -> pd.DataFrame:
    """OpenSAFELY annual ADHD diagnosis prevalence by sex. Population-weighted across age bands."""
    df = load_fact_table()
    sub = df.loc[
        (df["source"] == "opensafely")
        & (df["measure_code"] == "ADHD_recorded_prevalence")
        & (df["sex"].isin(["male", "female"]))
    ].copy()

    sub["num"] = sub["value"] / 100.0 * sub["denominator"]
    out = (
        sub.groupby(["date_start", "sex"], as_index=False)
           .agg(numerator=("num", "sum"), denominator=("denominator", "sum"))
    )
    out["rate_pct"] = out["numerator"] / out["denominator"] * 100
    return out.sort_values(["sex", "date_start"]).reset_index(drop=True)


@st.cache_data(ttl=3600)
def chart_data_medication_6month_by_sex() -> pd.DataFrame:
    """OpenSAFELY 6-month rolling medication prevalence among diagnosed, by sex."""
    df = load_fact_table()
    sub = df.loc[
        (df["source"] == "opensafely")
        & (df["measure_code"] == "ADHD_patients_with_medication_prev_6_months")
        & (df["sex"].isin(["male", "female"]))
    ].copy()

    sub["num"] = sub["value"] / 100.0 * sub["denominator"]
    out = (
        sub.groupby(["date_start", "sex"], as_index=False)
           .agg(numerator=("num", "sum"), denominator=("denominator", "sum"))
    )
    out["rate_pct"] = out["numerator"] / out["denominator"] * 100
    return out.sort_values(["sex", "date_start"]).reset_index(drop=True)


@st.cache_data(ttl=3600)
def chart_data_time_to_prescription() -> pd.DataFrame:
    """
    OpenSAFELY median weeks from ADHD diagnosis to first prescription,
    by age band over years. Uses OpenSAFELY's published medians for both
    sexes combined (sex == "all"); medians cannot be averaged across groups.
    """
    df = load_fact_table()
    sub = df.loc[
        (df["source"] == "opensafely")
        & (df["measure_code"] == "Median_time_diagnosis_to_medication_weeks")
        & (df["age_band_raw"].notna())
        & (df["sex"] == "all")
    ].copy()

    out = (
        sub.groupby(["date_start", "age_band_raw"], as_index=False)
           .agg(weeks=("value", "mean"))
    )
    return out


# --- Formatters for display ---

def fmt_count(n) -> str:
    if n is None:
        return "n/a"
    return f"{n:,}"


def fmt_count_short(n) -> str:
    if n is None:
        return "n/a"
    if n >= 1_000_000:
        return f"{n / 1_000_000:.2f}M"
    if n >= 1_000:
        return f"{n / 1_000:.0f}K"
    return str(n)


def fmt_pct(x, decimals: int = 0) -> str:
    if x is None:
        return "n/a"
    return f"{x * 100:.{decimals}f}%"


def fmt_multiplier(x, decimals: int = 1) -> str:
    if x is None:
        return "n/a"
    return f"{x:.{decimals}f}x"


def fmt_ratio(x) -> str:
    if x is None:
        return "n/a"
    return f"~{round(x)} : 1"
