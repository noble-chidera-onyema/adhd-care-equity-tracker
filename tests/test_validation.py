"""
Checks that the harmonised fact table still reproduces the published figures.

These are the same five checks the dashboard runs on its Methodology page,
plus one for the male prevalence growth quoted in the README. They read the
dashboard's own loader, so a pass means the numbers people see on the live
site match the source publications.

Run from the repository root with:  pytest

Copyright (c) 2026 Noble Chidera Onyema. MIT licence, see LICENSE.
"""

import sys
from pathlib import Path

import pandas as pd
import pytest

APP_DIR = Path(__file__).resolve().parent.parent / "app"
sys.path.insert(0, str(APP_DIR))

from data.loader import (  # noqa: E402
    load_fact_table,
    kpi_open_referrals,
    kpi_combined_estimate,
    kpi_female_diagnosis_growth,
)


@pytest.fixture(scope="module")
def df():
    return load_fact_table()


def test_open_referrals_match_november_2026_release():
    k = kpi_open_referrals()
    assert k["date"] == pd.Timestamp("2026-09-01")
    assert k["value"] == 835390


def test_combined_estimate_matches_august_2026_release():
    k = kpi_combined_estimate()
    assert k["mental_health"] == 780430
    assert k["community_paediatrics"] == 179232
    assert k["value"] == 959662
    assert k["mental_health"] + k["community_paediatrics"] == k["value"]


def test_icb_rows_add_up_to_england_total(df):
    k = kpi_open_referrals()
    icb = df[
        (df["source"] == "mi_adhd")
        & (df["geo_level"] == "icb")
        & (df["measure_code"] == "ADHD003")
        & (df["date_start"] == k["date"])
    ]
    # Every published cell is rounded to the nearest five, so each can be out by 2.5.
    assert len(icb) > 0
    assert abs(icb["value"].sum() - k["value"]) <= 2.5 * len(icb)


def test_female_prevalence_growth():
    k = kpi_female_diagnosis_growth()
    assert round(k["first_rate_pct"], 3) == 0.160
    assert round(k["last_rate_pct"], 3) == 0.923
    assert round(k["multiplier"], 1) == 5.8


def test_male_prevalence_growth(df):
    # Population-weighted across age bands, the same method as the female figure.
    sub = df[
        (df["source"] == "opensafely")
        & (df["measure_code"] == "ADHD_recorded_prevalence")
        & (df["sex"] == "male")
    ].copy()
    sub["num"] = sub["value"] / 100.0 * sub["denominator"]
    annual = sub.groupby("date_start").agg(num=("num", "sum"), den=("denominator", "sum"))
    rate = (annual["num"] / annual["den"] * 100).sort_index()
    assert round(rate.iloc[0], 2) == 0.69
    assert round(rate.iloc[-1], 2) == 1.63
    assert round(rate.iloc[-1] / rate.iloc[0], 1) == 2.3


def test_childrens_commissioner_ethnicity_shares_sum_to_100(df):
    shares = df.loc[
        (df["source"] == "cco")
        & (df["measure_code"] == "ADHD_diagnosis_share_by_ethnicity"),
        "value",
    ]
    assert len(shares) > 0
    assert 99.5 <= shares.sum() <= 100.5
