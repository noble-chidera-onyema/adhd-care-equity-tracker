"""
ADHD Care Equity Tracker UK: Streamlit app entry.

Overview shows the header, data freshness banner and KPI strip. The other pages
open with their own heading and a loading skeleton, scrolled to the top.

Copyright (c) 2026 Noble Chidera Onyema. All Rights Reserved.
See LICENSE and NOTICE.md in the project root.
"""

import time

import streamlit as st
import streamlit.components.v1 as components

from components.theme import apply_theme, kpi_card, skeleton
from data.loader import (
    chart_data_share_by_band,
    chart_data_inflow_outflow,
    chart_data_stock_vs_flow,
    chart_data_age_distribution,
    chart_data_ethnicity_distribution,
    chart_data_ethnicity_disparity,
    chart_data_diagnosis_prevalence_by_sex,
    chart_data_medication_6month_by_sex,
    chart_data_time_to_prescription,
    load_fact_table,
    data_freshness,
    kpi_open_referrals,
    kpi_no_first_contact,
    kpi_share_104_weeks,
    kpi_female_diagnosis_growth,
    kpi_asian_underrepresentation,
    fmt_count,
    fmt_pct,
    fmt_multiplier,
    fmt_ratio,
)
from views.overview import render as render_overview
from views.waiting_times import render as render_waiting_times
from views.demographics import render as render_demographics
from views.trends import render as render_trends
from views.regions import render as render_regions
from views.methodology import render as render_methodology

# --- Page setup ---
apply_theme()


# --- View routing ---
VIEWS = {
    "overview": {
        "label": "Overview",
        "intro": None,
        "render": render_overview,
        "loaders": [],
    },
    "waiting_times": {
        "label": "Waiting Times",
        "intro": "How long people have been waiting, how many have not yet had a first contact, "
                 "how many referrals join and leave each month, and how much of the list's growth "
                 "the published flows explain.",
        "render": render_waiting_times,
        "loaders": [chart_data_share_by_band, chart_data_inflow_outflow, chart_data_stock_vs_flow],
    },
    "demographics": {
        "label": "Demographics",
        "intro": "Who is on the open list by age, gender and ethnicity, and how ADHD diagnoses "
                 "compare with the child population.",
        "render": render_demographics,
        "loaders": [chart_data_age_distribution, chart_data_ethnicity_distribution,
                    chart_data_ethnicity_disparity],
    },
    "regions": {
        "label": "Regions and ICBs",
        "intro": "How the open list compares across NHS regions and the 36 integrated care boards, "
                 "per 1,000 registered patients, with the share waiting longest and the share not yet seen.",
        "render": render_regions,
        "loaders": [load_fact_table],
    },
    "trends": {
        "label": "Trends",
        "intro": "Nine years of OpenSAFELY GP records: recorded diagnosis, medication, "
                 "and time from diagnosis to first prescription.",
        "render": render_trends,
        "loaders": [chart_data_diagnosis_prevalence_by_sex, chart_data_medication_6month_by_sex,
                    chart_data_time_to_prescription],
    },
    "methodology": {
        "label": "Methodology",
        "intro": "Where the data comes from, how every headline figure is checked, "
                 "and what the data cannot tell you.",
        "render": render_methodology,
        "loaders": [load_fact_table],
    },
}

if "view" not in st.session_state:
    st.session_state["view"] = "overview"
if "nav_count" not in st.session_state:
    st.session_state["nav_count"] = 0


def _go(view_key: str):
    """Nav button callback: switch view and remember that the user navigated."""
    if st.session_state["view"] != view_key:
        st.session_state["view"] = view_key
        st.session_state["just_navigated"] = True
    st.session_state["nav_count"] += 1


# --- Sidebar ---
with st.sidebar:
    st.markdown(
        """
        <div style="padding: 1rem 0.5rem 1.5rem 0.5rem;">
            <div style="font-size: 1.125rem; font-weight: 700; color: #1F4E79;
                        letter-spacing: -0.01em;">ACE</div>
            <div style="font-size: 0.75rem; color: #555555; margin-top: 0.2rem;
                        line-height: 1.4;">ADHD Care Equity<br>Tracker UK</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    for key, spec in VIEWS.items():
        st.button(
            spec["label"],
            key=f"nav_{key}",
            use_container_width=True,
            type="primary" if st.session_state["view"] == key else "secondary",
            on_click=_go,
            args=(key,),
        )

    st.markdown(
        """
        <div style="margin-top: 3rem; padding: 1.5rem 0.5rem 0 0.5rem;
                    border-top: 1px solid #E5E5E0;
                    font-size: 0.75rem; color: #555555; line-height: 1.6;">
            Noble Chidera Onyema<br>
            MSc Applied AI portfolio<br>
            <a href="https://github.com/noble-chidera-onyema/adhd-care-equity-tracker"
               style="color: #1F4E79; text-decoration: none;">Source on GitHub</a>
        </div>
        """,
        unsafe_allow_html=True,
    )


view = st.session_state["view"]
spec = VIEWS[view]


def render_overview_header():
    """Brand header, data freshness banner and KPI strip. Overview page only."""
    # --- Header ---
    st.markdown(
        """
        <div class="ace-header">
            <div class="ace-brand">ADHD Care Equity Tracker UK</div>
            <div class="ace-tagline">
                Public ADHD waiting-time data for England in one place. Built on NHS England,
                Children's Commissioner, OpenSAFELY, and Commons Library sources published up to November 2026.
                Covers England only; Scotland, Wales and Northern Ireland publish separately.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


    # --- Data freshness banner ---
    fresh = data_freshness()
    SOURCE_PRETTY = {
        "mi_adhd":         "NHS England MI-ADHD",
        "opensafely":      "OpenSAFELY",
        "cco":             "Children's Commissioner",
        "commons_library": "Commons Library CBP-10551",
    }

    freshness_parts = []
    for src_key, src_name in SOURCE_PRETTY.items():
        latest = fresh["sources_latest"].get(src_key)
        if latest is not None:
            part = f"<strong>{src_name}</strong> through {latest.strftime('%b %Y')}"
            if src_key == "mi_adhd" and fresh.get("mi_adhd_release"):
                part += f" ({fresh['mi_adhd_release']} release)"
            freshness_parts.append(part)

    freshness_html = " · ".join(freshness_parts)
    parquet_str = fresh["parquet_built"].strftime("%d %b %Y")

    st.markdown(
        f"""
        <div class="ace-freshness">
            {freshness_html}<br>
            Harmonised fact table built {parquet_str}. Data refreshes when source publishers release new files.
        </div>
        """,
        unsafe_allow_html=True,
    )


    # --- KPI strip ---
    k1 = kpi_open_referrals()
    k2 = kpi_no_first_contact()
    k3 = kpi_share_104_weeks()
    k4 = kpi_female_diagnosis_growth()
    k5 = kpi_asian_underrepresentation()

    growth_note = ""
    if k1["year_ago_value"]:
        growth = k1["value"] / k1["year_ago_value"] - 1
        growth_note = f" Up {growth:.0%} on {k1['year_ago_date'].strftime('%b %Y')} ({k1['year_ago_value']:,})."

    share_note = f"{k3['count']:,} referrals in {k3['date'].strftime('%b %Y')}."
    if k3["first_value"] is not None:
        share_note = (
            f"{k3['count']:,} referrals, up from {k3['first_count']:,} in {k3['first_date'].strftime('%b %Y')}. "
            f"The share fell from {fmt_pct(k3['first_value'])} as new referrals joined."
        )

    KPI_CARDS = [
        {
            "label": "Open ADHD referrals, mental health services",
            "value": fmt_count(k1["value"]),
            "note":  f"England, {k1['date'].strftime('%b %Y')}. Matches NHS England's published figure.{growth_note}",
        },
        {
            "label": "No first contact yet",
            "value": fmt_pct(k2["value"]),
            "note":  f"{k2['count']:,} open referrals with no first contact recorded, {k2['date'].strftime('%b %Y')}.",
        },
        {
            "label": "Share waiting 104+ weeks",
            "value": fmt_pct(k3["value"]),
            "note":  share_note,
        },
        {
            "label": "Female recorded ADHD prevalence, growth",
            "value": fmt_multiplier(k4["multiplier"]),
            "note":  f"OpenSAFELY GP records, {k4['first_date'].year}/{(k4['first_date'].year + 1) % 100:02d} to {k4['last_date'].year}/{(k4['last_date'].year + 1) % 100:02d}.",
        },
        {
            "label": "Asian children, share of ADHD diagnoses",
            "value": fmt_ratio(k5["ratio"]),
            "note":  f"{k5['diagnosis_share_pct']:.1f}% of children diagnosed with ADHD vs ~{k5['census_share_pct']:.0f}% of all children. CCO Oct 2024, 2022-24 data.",
        },
    ]

    cols = st.columns(5, gap="medium")
    for col, kpi in zip(cols, KPI_CARDS):
        with col:
            st.markdown(kpi_card(**kpi), unsafe_allow_html=True)


def render_page_header(spec: dict):
    """Compact header for the other pages, so a page change is obvious at a glance."""
    st.markdown(
        f"""
        <div class="ace-page-header">
            <div class="ace-page-kicker">ADHD Care Equity Tracker UK</div>
            <h1 class="ace-page-title">{spec['label']}</h1>
            <div class="ace-tagline">{spec['intro']}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_skeleton():
    st.markdown(
        '<div class="ace-skeleton-wrap">'
        + skeleton("skeleton-title")
        + skeleton("skeleton-line")
        + skeleton("skeleton-line skeleton-line-short")
        + skeleton("skeleton-chart")
        + skeleton("skeleton-title")
        + skeleton("skeleton-chart")
        + "</div>",
        unsafe_allow_html=True,
    )


just_navigated = st.session_state.pop("just_navigated", False)

# --- After navigation: close the sidebar on narrow screens and jump to the top ---
# Runs before the page content so the skeleton is in view while the data loads.
if just_navigated:
    components.html(
        f"""
        <script>
        // nav {st.session_state["nav_count"]}
        const doc = window.parent.document;
        const main = doc.querySelector('[data-testid="stMain"]') || doc.querySelector('section.main');
        if (main) main.scrollTo({{top: 0}});
        window.parent.scrollTo({{top: 0}});
        if (window.parent.innerWidth < 768) {{
            const close = doc.querySelector('[data-testid="stSidebarCollapseButton"] button');
            const sidebar = doc.querySelector('[data-testid="stSidebar"]');
            if (close && sidebar && sidebar.getAttribute('aria-expanded') === 'true') close.click();
        }}
        </script>
        """,
        height=0,
    )


# --- Page content ---
if view == "overview":
    render_overview_header()
    render_overview()
else:
    render_page_header(spec)
    body_slot = st.empty()
    if just_navigated:
        # Show the skeleton while this page's data loads, and for long enough to be seen,
        # so the switch from the previous page is visible even when the data is cached.
        with body_slot.container():
            render_skeleton()
        started = time.monotonic()
        for loader in spec["loaders"]:
            loader()
        remaining = 0.45 - (time.monotonic() - started)
        if remaining > 0:
            time.sleep(remaining)
    with body_slot.container():
        spec["render"]()


# --- Footer ---
st.markdown(
    """
    <div class="ace-footer">
        ADHD Care Equity Tracker UK · Educational research artefact, not a clinical tool ·
        © 2026 Noble Chidera Onyema. All Rights Reserved.
        Data: NHS England, Children's Commissioner for England, OpenSAFELY, House of Commons Library.
        Source code under All Rights Reserved licence;
        <a href="https://github.com/noble-chidera-onyema/adhd-care-equity-tracker">repository</a>.
    </div>
    """,
    unsafe_allow_html=True,
)
