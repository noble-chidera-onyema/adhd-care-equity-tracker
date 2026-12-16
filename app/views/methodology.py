"""
app/views/methodology.py: Methodology view.

Seven sections: about, sources, live validation queries (five), definitions,
limitations, scope decisions, reproducibility.

Copyright (c) 2026 Noble Chidera Onyema. MIT licence, see LICENSE.
"""

import pandas as pd
import streamlit as st

from data.loader import (
    data_freshness,
    load_fact_table,
    kpi_open_referrals,
    kpi_combined_estimate,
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

            "The analytical work is in seven Jupyter notebooks (in <code>notebooks/</code>) "
            "which ingest, clean, validate, and harmonise data from NHS England MI-ADHD (national, "
            "region and ICB), NHS England GP registrations, the Children's Commissioner for England, "
            "OpenSAFELY, and the House of Commons Library. Each MI-ADHD release is checked against the "
            "headline figures printed on its publication page before it is used.",

            "<strong>This is an independent educational research artefact.</strong> It is not a clinical tool, not a peer-reviewed analysis, and not "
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
        ("NHS England MI-ADHD (Feb, Aug and Nov 2026 releases)",
         "Open referrals, waiting bands, first contact, new and closed referrals, age, gender and ethnicity; "
         "region and ICB files (Nov 2026); community paediatrics waiting list (to Jun 2026)",
         fresh["sources_latest"].get("mi_adhd"),
         "Open Government Licence v3.0"),
        ("NHS England, Patients Registered at a GP Practice (Sep 2026)",
         "Registered patients by region and ICB, children and adults, as denominators for the Regions page",
         pd.Timestamp("2026-09-01"),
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
        'Five checks executed live against the harmonised parquet on every page load. '
        'All five must pass; if any fails the data pipeline has drifted from source and '
        'the dashboard\'s numbers cannot be trusted.'
        '</div>',
        unsafe_allow_html=True,
    )

    df = load_fact_table()

    # Validation 1: latest open list against NHS England's published figure
    k1 = kpi_open_referrals()
    _render_validation_row(
        f"1. MI-ADHD ADHD003 open referrals at {k1['date'].strftime('%b %Y')}",
        f"computed: {k1['value']:,}",
        "official (MI-ADHD November 2026): 835,390",
        k1["value"] == 835390,
    )

    # Validation 2: combined estimate, same release
    kc = kpi_combined_estimate()
    _render_validation_row(
        f"2. Mental health plus community paediatrics at {kc['date'].strftime('%b %Y')}",
        f"computed: {kc['mental_health']:,} + {kc['community_paediatrics']:,} = {kc['value']:,}",
        "official (MI-ADHD August 2026): 959,662",
        kc["value"] == 959662,
    )

    # Validation 3: ICB rows add up to the national total within rounding
    icb = df[(df["source"] == "mi_adhd") & (df["geo_level"] == "icb") & (df["measure_code"] == "ADHD003")
             & (df["date_start"] == k1["date"])]
    icb_total = icb["value"].sum()
    cells = len(icb)
    _render_validation_row(
        "3. ICB rows add up to the England total",
        f"computed: {icb_total:,.0f} across {icb['geo_code'].nunique()} ICB codes (incl. unassigned)",
        f"expected: {k1['value']:,} within rounding to the nearest five ({cells} cells, so up to {2.5 * cells:,.0f})",
        abs(icb_total - k1["value"]) <= 2.5 * cells,
    )

    # Validation 4: OpenSAFELY female prevalence endpoints
    k4 = kpi_female_diagnosis_growth()
    v4_ok = (
        k4["multiplier"] is not None
        and 5.5 < k4["multiplier"] < 6.0
        and 0.15 < k4["first_rate_pct"] < 0.17
        and 0.85 < k4["last_rate_pct"] < 0.95
    )
    _render_validation_row(
        "4. OpenSAFELY female ADHD prevalence growth",
        f"computed: {k4['first_rate_pct']:.3f}% to {k4['last_rate_pct']:.3f}% ({k4['multiplier']:.2f}x)",
        "expected: 0.160% to 0.923% (5.8x)",
        v4_ok,
    )

    # Validation 5: CCO ethnicity shares
    cco_shares = df.loc[
        (df["source"] == "cco")
        & (df["measure_code"] == "ADHD_diagnosis_share_by_ethnicity"),
        "value"
    ]
    eth_sum = cco_shares.sum()
    _render_validation_row(
        "5. Children's Commissioner Table 12 ethnicity shares sum to 100%",
        f"computed: {eth_sum:.1f}%",
        "expected: 100.0% (small rounding allowed)",
        99.5 <= eth_sum <= 100.5,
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

            "<strong>ADHD004 and ADHD005:</strong> the open list split by first contact. ADHD004 counts "
            "open referrals with no first contact recorded; ADHD005 counts those that have had a first "
            "contact but are still waiting for an assessment. Together they make up ADHD003.",

            "<strong>ADHD006 and ADHD007:</strong> referrals closed and new referrals received each "
            "month. These are the flow indicators.",

            "<strong>Release:</strong> MI-ADHD is published quarterly, and each release covers the latest "
            "13 months. Later releases revise earlier months. The national series on this dashboard takes "
            "each month from the most recent release that covers it.",

            "<strong>MHSDS:</strong> the Mental Health Services Data Set, the source of MI-ADHD's "
            "referral figures. It does not cover community health services, which is why the "
            "community paediatrics list is added separately.",

            "<strong>CHS SitRep:</strong> the Community Health Services situation report. Until the "
            "August 2026 release, MI-ADHD used its community paediatrics waiting list (ADHD008; 179,232 "
            "in June 2026) as a proxy for children and young people waiting for an ADHD assessment. It "
            "includes other paediatric activity and no adults. From November 2026 it is published only "
            "in the Community Health Services waiting list publication.",

            "<strong>ICB:</strong> integrated care board, the NHS body that plans and pays for services "
            "in an area. England has 36 since the 2026 mergers. The Regions page compares them per "
            "1,000 patients registered at a GP practice in September 2026.",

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
            "<strong>Later releases revise earlier months.</strong> December 2025 was first published "
            "as 562,480 open referrals and is 580,140 in the November 2026 release (+3.1%); October 2025 "
            "moved from 534,980 to 584,540 (+9.3%). NHS England had flagged incomplete data from one "
            "provider for November and December 2025. The latest months shown here may be revised in "
            "the same way.",

            "<strong>Stock-flow reconciliation gap.</strong> Within the November 2026 release, the open "
            "list grew by 297,125 from September 2025 to September 2026, but new minus closed referrals "
            "add up to 101,540 (34%). The other 195,585 is not explained by the published flows. On the "
            "February 2026 release, as first published, flows explained 17% of the growth from December "
            "2024 to December 2025 (about 163,000 unexplained, 81,000 of it in February 2025). Likely "
            "causes are late and corrected submissions, providers starting to submit, and overlap between "
            "indicator definitions. Documented in notebooks 02b and 03.",

            "<strong>Nearly half the list has no usable ethnicity.</strong> In September 2026 "
            "\"UNKNOWN\" and \"Not stated\" together covered 47.6% of the open list, up from 32.4% in "
            "December 2025 (as first published). Per-capita disparity analysis from MI-ADHD is not "
            "possible, which is why the disparity finding uses the Children's Commissioner report instead.",

            "<strong>Region and ICB comparisons are indicative.</strong> The files break down by age only. "
            "NHS England does not say whether a referral is assigned to the patient's ICB or the "
            "provider's, and 5,350 referrals in September 2026 could not be assigned. Children assessed "
            "in community paediatrics are not counted, so child rates partly reflect where each area "
            "assesses children. Year-on-year growth by ICB is not shown because some ICBs' figures jump "
            "by several hundred per cent as providers start submitting.",

            "<strong>Rounding and suppression.</strong> NHS England rounds every MI-ADHD count to the "
            "nearest five and suppresses values from 0 to 4. Sums across breakdowns can therefore differ "
            "slightly from published totals: new referrals in September 2026 add up to 38,385 across age "
            "groups against a published 38,365.",

            "<strong>Short MI-ADHD activity time series.</strong> Activity indicators run from December "
            "2024. Too short, with the reconciliation gap above, for credible long-horizon forecasting.",

            "<strong>The community paediatrics proxy has stopped.</strong> The combined estimate "
            "(mental health plus community paediatrics) ends at June 2026, the last month MI-ADHD "
            "published both.",

            "<strong>OpenSAFELY covers around 44% of patients.</strong> OpenSAFELY's ADHD analysis "
            "uses data from GP practices running TPP software, around 44% of registered patients "
            "in England by NHS England's figure. Practices on other systems (mainly EMIS) are not included, "
            "and TPP practices are not spread evenly across England, so rates may differ from the "
            "national picture.",

            "<strong>England only.</strong> Despite the project name, the data covers England. Scotland's "
            "neurodevelopmental waits are not routinely published; Welsh and Northern Irish data is "
            "fragmented across different publishers.",

            "<strong>Corrections (December 2026).</strong> Earlier versions showed an England "
            "waiting list of 2.76 million, built on a community services figure of 2,197,176. "
            "NHS England's MI-ADHD Table 7 gives 172,677 for December 2025, so the combined figure "
            "for that month is up to 735,157, the same total NHS England publishes. Earlier versions also "
            "described the Children's Commissioner ethnicity shares as referrals; they are diagnoses. The "
            "unknown-ethnicity share, the 104+ weeks baseline and the time-to-prescription chart have also "
            "been corrected. A correction in early December 2026 briefly changed OpenSAFELY coverage to 38%; "
            "NHS England's figure of around 44% has been restored.",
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
            'Licence: MIT for the code; CC BY 4.0 for the text and charts. Source data keep their own licences.',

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

# Run the notebooks in this order: 01, 02, 02b, 03, 04, 05, 06.
# They download their source data on first run.
jupyter lab

# After notebook 06 finishes, launch the dashboard
cd app
streamlit run streamlit_app.py''',
        language="bash",
    )

    st.markdown(
        _prose(
            "The notebooks download their source data from NHS England and other publishers on first "
            "run. Notebook 02b adds the August and November 2026 MI-ADHD releases, the region and ICB "
            "files and GP registrations. Notebook 06 reads the processed outputs of 02b, 04 and 05 and "
            "builds the harmonised DuckDB fact table and parquet.",

            "<strong>Contact:</strong> Noble Chidera Onyema, onyemanoble1628@gmail.com",
        ),
        unsafe_allow_html=True,
    )
