"""
app/views/methodology.py: Methodology view.

Seven sections: about, sources, live validation queries, definitions,
limitations, scope decisions, reproducibility.

Copyright (c) 2026 Noble Chidera Onyema. All Rights Reserved.
"""

import pandas as pd
import streamlit as st

from data.loader import (
    data_freshness,
    load_fact_table,
    kpi_open_referrals,
    kpi_female_diagnosis_growth,
)


# Style constants
PROSE_STYLE = "font-size: 0.95rem; line-height: 1.7; color: #1A1A1A;"


def _prose(*paragraphs: str) -> str:
    """Render multiple paragraphs as continuous HTML, with no blank lines between <p> tags."""
    body = "".join(f"<p>{p}</p>" for p in paragraphs)
    return f'<div style="{PROSE_STYLE}">{body}</div>'


def render():
    _render_about()
    _render_sources()
    _render_validation()
    _render_definitions()
    _render_limitations()
    _render_scope_decisions()
    _render_reproducibility()


def _render_about():
    st.markdown(
        '<div class="ace-section-title">About this project</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        _prose(
            "The ADHD Care Equity Tracker UK brings together publicly available ADHD waiting-time "
            "data for England from several sources, with the headline findings and the data "
            "quality limitations side by side.",

            "The analytical work is in six numbered Jupyter notebooks (in <code>notebooks/</code>) "
            "which ingest, clean, validate, and harmonise data from NHS England MI-ADHD, the "
            "Children's Commissioner for England, OpenSAFELY, and the House of Commons Library. "
            "The resulting fact table reproduces every source's published headline figure to the unit.",

            "<strong>This is an educational research artefact built as part of an MSc Applied AI "
            "portfolio.</strong> It is not a clinical tool, not a peer-reviewed analysis, and not "
            "a substitute for official NHS statistics.",
        ),
        unsafe_allow_html=True,
    )


def _render_sources():
    st.markdown(
        '<div class="ace-section-title">Data sources</div>',
        unsafe_allow_html=True,
    )

    fresh = data_freshness()

    sources = [
        ("NHS England MI-ADHD",
         "Open referral counts, waiting bands, flow, age and ethnicity breakdowns; community paediatrics waiting list (Table 7)",
         fresh["sources_latest"].get("mi_adhd"),
         "Open Government Licence v3.0"),
        ("OpenSAFELY ADHD analysis",
         "9-year diagnosis prevalence, medication prevalence, time to prescription",
         fresh["sources_latest"].get("opensafely"),
         "Open Government Licence v3.0"),
        ("Children's Commissioner ND report (Oct 2024)",
         "Shares of children diagnosed with ADHD by ethnicity (Table 12, p108), waiting time headlines",
         fresh["sources_latest"].get("cco"),
         "Crown Copyright (fair dealing for research)"),
        ("Commons Library briefing CBP-10551",
         "ADHD prevalence estimate and waiting list headlines, used as a cross-check",
         fresh["sources_latest"].get("commons_library"),
         "Open Parliament Licence v3.0"),
    ]

    rows_html = ""
    for name, used_for, latest, licence in sources:
        latest_str = latest.strftime("%b %Y") if pd.notna(latest) else "n/a"
        rows_html += f"""
        <tr>
            <td style="padding: 0.75rem 1rem; border-bottom: 1px solid #E5E5E0; font-weight: 600; color: #1A1A1A; vertical-align: top;">{name}</td>
            <td style="padding: 0.75rem 1rem; border-bottom: 1px solid #E5E5E0; color: #1A1A1A; vertical-align: top;">{used_for}</td>
            <td style="padding: 0.75rem 1rem; border-bottom: 1px solid #E5E5E0; color: #555555; vertical-align: top; white-space: nowrap;">{latest_str}</td>
            <td style="padding: 0.75rem 1rem; border-bottom: 1px solid #E5E5E0; color: #555555; vertical-align: top;">{licence}</td>
        </tr>"""

    table_html = f"""
    <div style="background: #FFFFFF; border: 1px solid #E5E5E0; border-radius: 6px; overflow: hidden;">
        <table style="width: 100%; border-collapse: collapse; font-size: 0.9rem;">
            <thead>
                <tr style="background: #FAFAF8;">
                    <th style="text-align: left; padding: 0.75rem 1rem; font-weight: 600; font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.06em; color: #555555; border-bottom: 1px solid #E5E5E0;">Source</th>
                    <th style="text-align: left; padding: 0.75rem 1rem; font-weight: 600; font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.06em; color: #555555; border-bottom: 1px solid #E5E5E0;">Used for</th>
                    <th style="text-align: left; padding: 0.75rem 1rem; font-weight: 600; font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.06em; color: #555555; border-bottom: 1px solid #E5E5E0;">Latest data</th>
                    <th style="text-align: left; padding: 0.75rem 1rem; font-weight: 600; font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.06em; color: #555555; border-bottom: 1px solid #E5E5E0;">Licence</th>
                </tr>
            </thead>
            <tbody>{rows_html}
            </tbody>
        </table>
    </div>
    """

    st.markdown(table_html, unsafe_allow_html=True)


def _render_validation():
    st.markdown(
        '<div class="ace-section-title">Validation queries</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="ace-section-intro">'
        'Three checks executed live against the harmonised parquet on every page load. '
        'All three must pass; if any fails the data pipeline has drifted from source and '
        'the dashboard\'s numbers cannot be trusted.'
        '</div>',
        unsafe_allow_html=True,
    )

    df = load_fact_table()

    # Validation 1
    k1 = kpi_open_referrals()
    v1_ok = k1["value"] == 562480
    _render_validation_row(
        "1. MI-ADHD ADHD003 open referrals at Dec 2025",
        f"computed: {k1['value']:,}",
        "official: 562,480",
        v1_ok,
    )

    # Validation 2
    k4 = kpi_female_diagnosis_growth()
    v2_ok = (
        k4["multiplier"] is not None
        and 5.5 < k4["multiplier"] < 6.0
        and 0.15 < k4["first_rate_pct"] < 0.17
        and 0.85 < k4["last_rate_pct"] < 0.95
    )
    _render_validation_row(
        "2. OpenSAFELY female ADHD prevalence growth",
        f"computed: {k4['first_rate_pct']:.3f}% to {k4['last_rate_pct']:.3f}% ({k4['multiplier']:.2f}x)",
        "expected: 0.160% to 0.923% (5.8x)",
        v2_ok,
    )

    # Validation 3
    cco_shares = df.loc[
        (df["source"] == "cco")
        & (df["measure_code"] == "ADHD_referral_share_by_ethnicity"),
        "value"
    ]
    eth_sum = cco_shares.sum()
    v3_ok = 99.5 <= eth_sum <= 100.5
    _render_validation_row(
        "3. CCO p108 ethnicity shares sum to 100%",
        f"computed: {eth_sum:.1f}%",
        "expected: 100.0% (small rounding allowed)",
        v3_ok,
    )


def _render_validation_row(title, computed, expected, passed):
    status_color = "#2E7D32" if passed else "#C62828"
    status_text = "PASS" if passed else "FAIL"
    st.markdown(
        f'<div style="background: #FFFFFF; border: 1px solid #E5E5E0; border-left: 3px solid {status_color}; '
        f'border-radius: 4px; padding: 0.85rem 1rem; margin-bottom: 0.75rem; font-size: 0.9rem; line-height: 1.5;">'
        f'<div style="display: flex; justify-content: space-between; align-items: baseline;">'
        f'<strong style="color: #1A1A1A;">{title}</strong>'
        f'<span style="color: {status_color}; font-weight: 700; font-size: 0.8rem; letter-spacing: 0.06em;">{status_text}</span>'
        f'</div>'
        f'<div style="color: #555555; margin-top: 0.4rem; font-family: Consolas, Monaco, monospace; font-size: 0.85rem;">'
        f'<div>{computed}</div><div>{expected}</div>'
        f'</div>'
        f'</div>',
        unsafe_allow_html=True,
    )


def _render_definitions():
    st.markdown(
        '<div class="ace-section-title">Definitions</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        _prose(
            "<strong>Open referral:</strong> a referral to NHS mental health services that has not "
            "yet been closed and whose primary reason is \"neurodevelopmental conditions, excluding "
            "autism\". NHS England uses this as a proxy for ADHD referrals. It also covers conditions "
            "such as dyslexia, dyspraxia and Tourette syndrome, so it is likely to overstate ADHD "
            "referrals, and some people stay on the list after they have been diagnosed.",

            "<strong>ADHD003:</strong> NHS England MI-ADHD indicator for the number of open referrals at "
            "the end of the reporting month. Split into ADHD003a (up to 13 weeks), "
            "ADHD003b (13 to 52 weeks), ADHD003c (52 to 104 weeks) and ADHD003d (104 weeks or more).",

            "<strong>ADHD006 and ADHD007:</strong> referrals closed and new referrals received each "
            "month. These are the flow indicators.",

            "<strong>MHSDS:</strong> the Mental Health Services Data Set, the source of MI-ADHD's "
            "referral figures. It does not cover community health services, which is why the "
            "community paediatrics list is added separately.",

            "<strong>CHS SitRep:</strong> the Community Health Services situation report. MI-ADHD "
            "uses its community paediatrics waiting list (172,677 in December 2025) as a proxy for "
            "children and young people waiting for an ADHD assessment. It includes other paediatric "
            "activity and no adults.",

            "<strong>OpenSAFELY:</strong> a secure analytics platform for GP records, run by the "
            "Bennett Institute at the University of Oxford. The ADHD analysis covers patients at "
            "practices using TPP software, which NHS England puts at around 44% of patients "
            "registered in England.",

            "<strong>Diagnosis prevalence:</strong> the share of patients registered with a GP who "
            "have an ADHD diagnosis recorded in their GP record. Different from incidence (new "
            "diagnoses per year).",

            "<strong>Under-representation ratio:</strong> for a group, its share of the child "
            "population divided by its share of children diagnosed with ADHD. Asian children: "
            "12% / 1.4% = 8.6, shown as about 9 : 1.",
        ),
        unsafe_allow_html=True,
    )


def _render_limitations():
    st.markdown(
        '<div class="ace-section-title">Data quality and limitations</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        _prose(
            "<strong>National-level data only.</strong> MI-ADHD publishes England-level numbers "
            "with breakdowns by age, ethnicity, and waiting band but no regional, ICB, or Sub-ICB "
            "stratification. The Children's Commissioner October 2024 report partly fills the "
            "demographic dimensions but not the geographic one.",

            "<strong>Short MI-ADHD activity time series.</strong> Activity indicators (ADHD003, "
            "ADHD006, ADHD007) have 13 months of data at the time of writing. Too short for "
            "credible long-horizon forecasting, particularly given the unresolved stock-flow "
            "reconciliation gap.",

            "<strong>A third of MI-ADHD records have no usable ethnicity.</strong> In December 2025 "
            "\"UNKNOWN\" (23.5%) and \"Not stated\" (9.0%) together covered 32.4% of the open list, "
            "up from 26% a year earlier. Per-capita disparity analysis from MI-ADHD alone is limited "
            "by this, which is why the disparity finding uses the Children's Commissioner report "
            "instead.",

            "<strong>Stock-flow reconciliation gap.</strong> From January to December 2025, MI-ADHD's "
            "flow indicators (ADHD006 closed, ADHD007 new) account for about 17% of the change in "
            "the open list (ADHD003). The other 83%, about 163,000 referrals, may come from "
            "retrospective corrections under MHSDS's resubmission window, overlap between indicator "
            "definitions, or providers starting or stopping submissions. February 2025 alone accounts "
            "for about 81,000 of the gap. Documented in notebook 03, chart 6.",

            "<strong>Incomplete recent data.</strong> NHS England reports that one provider's data "
            "for December 2025, and to a lesser extent November 2025, is incomplete, which affects "
            "indicators ADHD003 to ADHD007.",

            "<strong>OpenSAFELY covers around 44% of patients.</strong> OpenSAFELY's ADHD analysis "
            "uses data from GP practices running TPP software, around 44% of registered patients "
            "in England by NHS England's figure. Practices on other systems (mainly EMIS) are not included, "
            "and TPP practices are not spread evenly across England, so rates may differ from the "
            "national picture.",

            "<strong>UK jurisdiction gaps.</strong> Scotland, Wales, and Northern Ireland data is "
            "not covered in the current iteration. Scotland's neurodevelopmental waits are not "
            "routinely published; Welsh and Northern Irish data is fragmented across different "
            "publishers.",

            "<strong>Corrections (December 2026).</strong> Earlier versions showed an England "
            "waiting list of 2.76 million, built on a community services figure of 2,197,176. "
            "NHS England's MI-ADHD Table 7 gives 172,677 for December 2025, so the combined figure "
            "is up to 735,157, the same total NHS England publishes. Earlier versions also described "
            "the Children's Commissioner ethnicity shares as referrals; they are diagnoses. The "
            "unknown-ethnicity share, the 104+ weeks baseline, the OpenSAFELY coverage figure and "
            "the time-to-prescription chart have also been corrected.",
        ),
        unsafe_allow_html=True,
    )


def _render_scope_decisions():
    st.markdown(
        '<div class="ace-section-title">Scope decisions</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        _prose(
            "<strong>Notebook 04 was originally scoped as ADHD UK patient survey ingestion.</strong> "
            "Replaced with the Children's Commissioner's October 2024 report, a statutory body's "
            "analysis of mental health (MHSDS) and community health (CSDS) data with demographic "
            "breakdowns that MI-ADHD does not publish. ADHD UK is a campaigning charity, and its "
            "published material is narrative rather than structured.",

            "<strong>Notebook 05 was originally scoped as Right to Choose provider data "
            "scraping.</strong> Replaced with OpenSAFELY's 9-year analysis of ADHD diagnosis and "
            "prescribing rates published alongside MI-ADHD, plus headline figures from House of "
            "Commons Library briefing CBP-10551. OpenSAFELY's series is longer, cleaner, and more "
            "authoritative than scraped provider pages.",

            "<strong>Notebook 07 (forecasting) was dropped from scope.</strong> MI-ADHD's "
            "13-month activity series is too short, and the stock-flow reconciliation gap is "
            "too large, to support credible long-horizon projection. A short illustrative "
            "extrapolation with heavy caveats was considered and rejected, because presenting noisy "
            "data with modelling polish would have weakened the project.",
        ),
        unsafe_allow_html=True,
    )


def _render_reproducibility():
    st.markdown(
        '<div class="ace-section-title">Reproducibility</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        _prose(
            'Source code and notebooks are public at '
            '<a href="https://github.com/noble-chidera-onyema/adhd-care-equity-tracker" '
            'style="color: #1F4E79;">github.com/noble-chidera-onyema/adhd-care-equity-tracker</a>. '
            'Licence: All Rights Reserved.',

            'To reproduce locally:',
        ),
        unsafe_allow_html=True,
    )

    st.code(
        '''git clone https://github.com/noble-chidera-onyema/adhd-care-equity-tracker.git
cd adhd-care-equity-tracker
py -3.11 -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
pip install -r requirements.txt

# Run the notebooks in order; 01 to 05 download source data on first run
jupyter lab

# After notebook 06 finishes, launch the dashboard
cd app
streamlit run streamlit_app.py''',
        language="bash",
    )

    st.markdown(
        _prose(
            "Notebooks 01 to 05 download their source data from NHS England and other publishers "
            "on first run. Notebook 06 reads the processed outputs of 02, 04, and 05 and builds "
            "the harmonised DuckDB fact table and parquet.",

            "<strong>Contact:</strong> Noble Chidera Onyema, onyemanoble1628@gmail.com",
        ),
        unsafe_allow_html=True,
    )
