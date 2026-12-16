"""
app/data/loader.py: reads the harmonised fact table and exposes
helper functions for the dashboard.

Copyright (c) 2026 Noble Chidera Onyema. MIT licence, see LICENSE.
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


WAITING_BAND_MAP = {
    "ADHD003a": "Up to 13 weeks",
    "ADHD003b": "13 to 52 weeks",
    "ADHD003c": "52 to 104 weeks",
    "ADHD003d": "104 weeks or more",
}
NO_CONTACT_BAND_MAP = {
    "ADHD004a": "Up to 13 weeks",
    "ADHD004b": "13 to 52 weeks",
    "ADHD004c": "52 to 104 weeks",
    "ADHD004d": "104 weeks or more",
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

CHILD_BANDS = ["People aged 0 to 4", "People aged 5 to 17"]
ADULT_BANDS = ["People aged 18 to 24", "People aged 25+"]


@st.cache_data(ttl=3600)
def load_fact_table() -> pd.DataFrame:
    if not PARQUET_PATH.exists():
        raise FileNotFoundError(
            f"adhd_atlas_fact.parquet not found at {PARQUET_PATH}. "
            "Run notebooks/06_harmonisation_duckdb.ipynb to generate it."
        )
    df = pd.read_parquet(PARQUET_PATH)
    df["date_start"] = pd.to_datetime(df["date_start"])
    return df


def _mi_national(df: pd.DataFrame) -> pd.Series:
    """Rows for national MI-ADHD counts broken down by age group (the England total)."""
    return (
        (df["source"] == "mi_adhd")
        & (df["geo_level"] == "national")
        & (df["age_band_raw"].notna())
    )


def _national_total(df: pd.DataFrame, code: str) -> pd.Series:
    """England total by month for one MI-ADHD indicator."""
    m = _mi_national(df) & (df["measure_code"] == code)
    return df.loc[m].groupby("date_start")["value"].sum().sort_index()


def _release_of(df: pd.DataFrame, month) -> str:
    m = _mi_national(df) & (df["measure_code"] == "ADHD003") & (df["date_start"] == month)
    notes = df.loc[m, "notes"].dropna()
    return notes.iloc[0].replace("MI-ADHD ", "").replace(" release", "") if not notes.empty else ""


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
    latest = sources_latest.get("mi_adhd")
    return {
        "sources_latest": sources_latest,
        "parquet_built": parquet_mtime,
        "mi_adhd_release": _release_of(df, latest) if latest is not None else "",
    }


# --- KPI computations ---

@st.cache_data(ttl=3600)
def kpi_open_referrals() -> dict:
    """Open referrals in mental health services, England, latest month, and a year earlier."""
    df = load_fact_table()
    s = _national_total(df, "ADHD003")
    latest = s.index.max()
    year_ago = latest - pd.DateOffset(years=1)
    return {
        "value": int(s[latest]),
        "date": latest,
        "release": _release_of(df, latest),
        "year_ago_value": int(s[year_ago]) if year_ago in s.index else None,
        "year_ago_date": year_ago,
    }


@st.cache_data(ttl=3600)
def kpi_combined_estimate() -> dict:
    """Mental health services plus the community paediatrics list, paired within one release.
    NHS England stopped publishing the community paediatrics measure in MI-ADHD after the
    August 2026 release, so the latest combined month is June 2026."""
    df = load_fact_table()
    sub = df[df["source"] == "mi_adhd_combined"]
    latest = sub["date_start"].max()
    row = sub[sub["date_start"] == latest].set_index("measure_code")
    return {
        "value": int(row.loc["combined_total", "value"]),
        "mental_health": int(row.loc["combined_mental_health", "value"]),
        "community_paediatrics": int(row.loc["combined_community_paediatrics", "value"]),
        "date": latest,
        "release": row.loc["combined_total", "notes"].replace("MI-ADHD ", "").replace(" release", ""),
    }


@st.cache_data(ttl=3600)
def kpi_no_first_contact() -> dict:
    """Share of the open list with no first contact recorded (ADHD004 / ADHD003)."""
    df = load_fact_table()
    total = _national_total(df, "ADHD003")
    nc = _national_total(df, "ADHD004")
    latest = total.index.max()
    return {
        "value": float(nc[latest] / total[latest]),
        "count": int(nc[latest]),
        "date": latest,
    }


@st.cache_data(ttl=3600)
def kpi_share_104_weeks() -> dict:
    """Share and number of open referrals open 104 weeks or more, latest month and a year earlier."""
    df = load_fact_table()
    total = _national_total(df, "ADHD003")
    band = _national_total(df, "ADHD003d")
    latest = total.index.max()
    year_ago = latest - pd.DateOffset(years=1)
    out = {
        "value": float(band[latest] / total[latest]),
        "count": int(band[latest]),
        "date": latest,
        "first_value": None,
        "first_count": None,
        "first_date": year_ago,
    }
    if year_ago in total.index:
        out["first_value"] = float(band[year_ago] / total[year_ago])
        out["first_count"] = int(band[year_ago])
    return out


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
        & (df["measure_code"] == "ADHD_diagnosis_share_by_ethnicity")
        & (df["ethnicity_coarse"] == "asian"),
        "value"
    ]
    if row.empty:
        return {"ratio": None}

    diagnosis_share = float(row.iloc[0])
    census_share = CENSUS_2021_CHILD_SHARES["asian"]
    return {
        "ratio": census_share / diagnosis_share,
        "diagnosis_share_pct": diagnosis_share,
        "census_share_pct": census_share,
    }


# --- Chart data: national ---

@st.cache_data(ttl=3600)
def chart_data_open_referrals_by_band() -> pd.DataFrame:
    df = load_fact_table()
    sub = df.loc[_mi_national(df) & (df["measure_code"].isin(WAITING_BAND_MAP.keys()))]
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
    sub = df.loc[_mi_national(df) & (df["measure_code"].isin(["ADHD006", "ADHD007"]))]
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
    """Monthly change in the open list against net flow, using only months from the
    latest release, so revisions between releases do not leak into the comparison."""
    df = load_fact_table()
    latest = df.loc[_mi_national(df) & (df["measure_code"] == "ADHD003"), "date_start"].max()
    release_note = df.loc[
        _mi_national(df) & (df["measure_code"] == "ADHD003") & (df["date_start"] == latest), "notes"
    ].iloc[0]
    one = df[_mi_national(df) & (df["notes"] == release_note)]

    def total(code):
        return one[one["measure_code"] == code].groupby("date_start")["value"].sum()

    out = pd.DataFrame({"open_list": total("ADHD003"), "new": total("ADHD007"), "closed": total("ADHD006")})
    out = out.sort_index()
    out["net_flow"] = out["new"] - out["closed"]
    out["observed_change"] = out["open_list"].diff()
    out = out.reset_index(names="date_start")
    out.attrs["release"] = release_note
    return out


@st.cache_data(ttl=3600)
def stock_vs_flow_summary() -> dict:
    data = chart_data_stock_vs_flow()
    change = data["open_list"].iloc[-1] - data["open_list"].iloc[0]
    net = data["net_flow"].iloc[1:].sum()
    return {
        "start": data["date_start"].iloc[0],
        "end": data["date_start"].iloc[-1],
        "change": float(change),
        "net_flow": float(net),
        "explained_share": float(net / change) if change else None,
        "unexplained": float(change - net),
        "months_positive": int((data["net_flow"] > 0).sum()),
        "months": int(len(data)),
        "release": data.attrs.get("release", ""),
    }


@st.cache_data(ttl=3600)
def chart_data_first_contact() -> pd.DataFrame:
    """Open list split by whether a first contact has been recorded (ADHD004 and ADHD005)."""
    df = load_fact_table()
    out = pd.DataFrame({
        "No first contact recorded": _national_total(df, "ADHD004"),
        "First contact recorded, still waiting": _national_total(df, "ADHD005"),
    }).reset_index(names="date_start")
    return out.melt(id_vars="date_start", var_name="status", value_name="value")


@st.cache_data(ttl=3600)
def chart_data_no_contact_bands() -> pd.DataFrame:
    """How long referrals with no first contact have been waiting, latest month."""
    df = load_fact_table()
    rows = []
    for code, band in NO_CONTACT_BAND_MAP.items():
        s = _national_total(df, code)
        rows.append({"band": band, "value": float(s.iloc[-1]), "date_start": s.index[-1]})
    out = pd.DataFrame(rows)
    out["share"] = out["value"] / out["value"].sum()
    return out


@st.cache_data(ttl=3600)
def chart_data_revisions() -> pd.DataFrame:
    """Every published value of the national open list, by month and release."""
    df = load_fact_table()
    sub = df[df["source"] == "mi_adhd_vintage"][["date_start", "value", "notes"]].copy()
    sub["release"] = sub["notes"].str.replace("MI-ADHD ", "", regex=False).str.replace(" release", "", regex=False)
    return sub.drop(columns="notes").sort_values(["release", "date_start"])


@st.cache_data(ttl=3600)
def chart_data_combined_estimate() -> pd.DataFrame:
    df = load_fact_table()
    sub = df[df["source"] == "mi_adhd_combined"]
    out = sub.pivot_table(index="date_start", columns="measure_code", values="value").reset_index()
    return out.rename(columns={
        "combined_mental_health": "mental_health",
        "combined_community_paediatrics": "community_paediatrics",
        "combined_total": "total",
    })


@st.cache_data(ttl=3600)
def chart_data_age_distribution() -> pd.DataFrame:
    df = load_fact_table()
    mask = _mi_national(df) & (df["measure_code"] == "ADHD003")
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
        & (df["geo_level"] == "national")
        & (df["measure_code"] == "ADHD003")
        & (df["ethnicity_raw"].notna())
    )
    latest = df.loc[mask, "date_start"].max()
    # MI-ADHD publishes two separate "UNKNOWN" rows (source codes "UNKNOWN" and
    # "Not Known"), so rows are summed by label; otherwise the chart draws two
    # overlapping bars for one category.
    sub = (
        df.loc[mask & (df["date_start"] == latest), ["ethnicity_raw", "value", "date_start"]]
        .groupby(["ethnicity_raw", "date_start"], as_index=False)["value"].sum()
    )
    sub = sub.sort_values("value", ascending=True)
    total = sub["value"].sum()
    sub["share"] = sub["value"] / total if total > 0 else 0
    return sub


@st.cache_data(ttl=3600)
def chart_data_gender_distribution() -> pd.DataFrame:
    df = load_fact_table()
    mask = (
        (df["source"] == "mi_adhd")
        & (df["geo_level"] == "national")
        & (df["measure_code"] == "ADHD003")
        & (df["sex"].notna())
    )
    latest = df.loc[mask, "date_start"].max()
    sub = (
        df.loc[mask & (df["date_start"] == latest)]
        .groupby("sex", as_index=False)["value"].sum()
    )
    sub["label"] = sub["sex"].str.replace("unknown", "Not known", regex=False).str.capitalize()
    sub["date_start"] = latest
    total = sub["value"].sum()
    sub["share"] = sub["value"] / total if total > 0 else 0
    return sub.sort_values("value", ascending=False)


# --- Chart data: regions and ICBs ---

@st.cache_data(ttl=3600)
def geo_equity_table(level: str = "icb") -> pd.DataFrame:
    """Per region or ICB, latest month: open referrals per 1,000 registered patients
    (all ages, children 0-17, adults 18+), share open 104+ weeks, share with no first
    contact, and closures per 100 new referrals over the last 12 months."""
    df = load_fact_table()
    mi = df[(df["source"] == "mi_adhd") & (df["geo_level"] == level) & (df["geo_code"] != "UNKNOWN")]
    latest = mi["date_start"].max()
    cur = mi[mi["date_start"] == latest]

    def by_code(code, bands=None):
        x = cur[cur["measure_code"] == code]
        if bands is not None:
            x = x[x["age_band_raw"].isin(bands)]
        return x.groupby("geo_code")["value"].sum()

    window = mi[(mi["date_start"] > latest - pd.DateOffset(years=1))
                & (mi["measure_code"].isin(["ADHD006", "ADHD007"]))]
    flows = window.groupby(["geo_code", "measure_code"])["value"].sum().unstack()

    pop = df[(df["source"] == "gp_registrations") & (df["geo_level"] == level)]
    pop = pop.pivot_table(index="geo_code", columns="age_band_raw", values="value")
    names = cur.drop_duplicates("geo_code").set_index("geo_code")["jurisdiction"]

    t = pd.DataFrame({
        "name": names,
        "open_referrals": by_code("ADHD003"),
        "open_children": by_code("ADHD003", CHILD_BANDS),
        "open_adults": by_code("ADHD003", ADULT_BANDS),
        "open_104_plus": by_code("ADHD003d"),
        "no_first_contact": by_code("ADHD004"),
        "new_12m": flows.get("ADHD007"),
        "closed_12m": flows.get("ADHD006"),
    }).join(pop)
    t["per_1000"] = t["open_referrals"] / t["all_ages"] * 1000
    t["children_per_1000"] = t["open_children"] / t["children_0_17"] * 1000
    t["adults_per_1000"] = t["open_adults"] / t["adults_18_plus"] * 1000
    t["share_104_plus"] = t["open_104_plus"] / t["open_referrals"]
    t["share_no_first_contact"] = t["no_first_contact"] / t["open_referrals"]
    t["closed_per_100_new"] = t["closed_12m"] / t["new_12m"] * 100
    t["date_start"] = latest
    return t.reset_index(names="geo_code").sort_values("per_1000", ascending=False).reset_index(drop=True)


@st.cache_data(ttl=3600)
def geo_unassigned() -> dict:
    """Open referrals NHS England could not assign to an ICB, latest month."""
    df = load_fact_table()
    mi = df[(df["source"] == "mi_adhd") & (df["geo_level"] == "icb") & (df["measure_code"] == "ADHD003")]
    latest = mi["date_start"].max()
    unknown = mi[(mi["date_start"] == latest) & (mi["geo_code"] == "UNKNOWN")]["value"].sum()
    return {"value": float(unknown), "date": latest}


@st.cache_data(ttl=3600)
def chart_data_ethnicity_disparity() -> pd.DataFrame:
    df = load_fact_table()
    cco = df.loc[
        (df["source"] == "cco")
        & (df["measure_code"] == "ADHD_diagnosis_share_by_ethnicity")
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
