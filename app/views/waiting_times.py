"""
app/views/waiting_times.py: Waiting Times view.

Five sections: composition of the queue, first contact, inflow vs outflow,
the stock-vs-flow reconciliation, and the combined estimate with revisions.

Copyright (c) 2026 Noble Chidera Onyema. MIT licence, see LICENSE.
"""

import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from data.loader import (
    chart_data_share_by_band,
    chart_data_first_contact,
    chart_data_no_contact_bands,
    chart_data_inflow_outflow,
    chart_data_stock_vs_flow,
    chart_data_combined_estimate,
    chart_data_revisions,
    kpi_combined_estimate,
    kpi_no_first_contact,
    kpi_share_104_weeks,
    stock_vs_flow_summary,
    plotly_axis_style,
    PLOTLY_FONT,
    WAITING_BAND_ORDER,
    WAITING_BAND_COLOURS,
)

REPO = "https://github.com/noble-chidera-onyema/adhd-care-equity-tracker/blob/main/notebooks"
NOTE_STYLE = "font-size: 0.8rem; color: #555555; margin-top: 0.5rem; line-height: 1.5;"
LEGEND = dict(orientation="h", yanchor="bottom", y=-0.34, xanchor="left", x=0,
              title_text="", font=dict(size=12, color="#1A1A1A"))


def render():
    _render_share_by_band()
    _render_first_contact()
    _render_inflow_outflow()
    _render_reconciliation()
    _render_combined_and_revisions()


def _layout(fig, height=440, **axes):
    fig.update_layout(
        height=height,
        margin=dict(l=10, r=10, t=10, b=60),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=PLOTLY_FONT,
        legend=LEGEND,
        hovermode="x unified",
        **axes,
    )


def _note(html):
    st.markdown(f'<div style="{NOTE_STYLE}">{html}</div>', unsafe_allow_html=True)


def _title(text, intro):
    st.markdown(f'<div class="ace-section-title">{text}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="ace-section-intro">{intro}</div>', unsafe_allow_html=True)


def _render_share_by_band():
    k = kpi_share_104_weeks()
    _title(
        "Composition of the queue over time",
        "The same open list as the Overview chart, scaled so each month sums to 100%. This removes "
        "the size of the list and shows only its make-up. The 104+ weeks band rose from 30% of the "
        "list in December 2024 to a peak of 38% in February 2026. Since then the share has fallen "
        f"({k['value']:.0%} in {k['date'].strftime('%B %Y')}) only because new referrals have swelled "
        f"the shorter bands: the number open 104 weeks or more still rose from {k['first_count']:,} to "
        f"{k['count']:,} over the last year.",
    )

    data = chart_data_share_by_band()
    fig = px.area(
        data, x="date_start", y="share", color="band",
        category_orders={"band": WAITING_BAND_ORDER},
        color_discrete_map=WAITING_BAND_COLOURS, groupnorm="fraction",
        labels={"date_start": "Month", "share": "Share of open list", "band": ""},
    )
    _layout(
        fig, height=460,
        xaxis=plotly_axis_style(title_text="Month", tickformat="%b %Y"),
        yaxis={**plotly_axis_style(title_text="Share of open list", tickformat=".0%"), "range": [0, 1]},
    )
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    _note(
        "Source: NHS England MI-ADHD (February, August and November 2026 releases), indicators "
        "ADHD003a to ADHD003d. Each month comes from the latest release that covers it. See "
        f'<a href="{REPO}/02b_mi_adhd_2026_releases.ipynb" style="color: #1F4E79;">notebook 02b</a>.'
    )


def _render_first_contact():
    k = kpi_no_first_contact()
    bands = chart_data_no_contact_bands()
    long_wait = bands.loc[bands["band"].isin(["52 to 104 weeks", "104 weeks or more"]), "value"].sum()
    _title(
        "Waiting for a first contact",
        f"Most people on the list have not been seen at all. In {k['date'].strftime('%B %Y')}, "
        f"{k['count']:,} open referrals ({k['value']:.0%}) had no first contact recorded, and "
        f"{long_wait:,.0f} of those had been waiting a year or more. The rest have had a first "
        "contact but are still waiting for an assessment. NHS England counts these separately "
        "(ADHD004 and ADHD005).",
    )

    data = chart_data_first_contact()
    fig = px.area(
        data, x="date_start", y="value", color="status",
        color_discrete_map={"No first contact recorded": "#C62828",
                            "First contact recorded, still waiting": "#9BC2E6"},
        category_orders={"status": ["No first contact recorded", "First contact recorded, still waiting"]},
        labels={"date_start": "Month", "value": "Open referrals", "status": ""},
    )
    _layout(
        fig, height=420,
        xaxis=plotly_axis_style(title_text="Month", tickformat="%b %Y"),
        yaxis=plotly_axis_style(title_text="Open referrals", tickformat=","),
    )
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

    bands = bands.copy()
    bands["label"] = bands.apply(lambda r: f"{r['value']:,.0f} ({r['share']:.0%})", axis=1)
    fig2 = px.bar(
        bands, x="band", y="value", text="label", color="band",
        color_discrete_map=WAITING_BAND_COLOURS, category_orders={"band": WAITING_BAND_ORDER},
        labels={"band": "", "value": "Referrals with no first contact"},
    )
    fig2.update_traces(textposition="outside", cliponaxis=False, textfont=dict(color="#1A1A1A", size=12))
    fig2.update_layout(
        showlegend=False, height=360, margin=dict(l=10, r=10, t=30, b=10),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font=PLOTLY_FONT,
        xaxis=plotly_axis_style(title_text=f"How long they have waited, {k['date'].strftime('%B %Y')}"),
        yaxis={**plotly_axis_style(title_text="Referrals", tickformat=","),
               "range": [0, bands["value"].max() * 1.22]},
    )
    st.plotly_chart(fig2, use_container_width=True, config={"displayModeBar": False})
    _note(
        "Source: NHS England MI-ADHD, indicators ADHD004 (open, no first contact recorded) and ADHD005 "
        "(open, first contact recorded, still waiting for an assessment). Together they make up ADHD003. "
        "The waiting bands are ADHD004a to ADHD004d."
    )


def _render_inflow_outflow():
    data = chart_data_inflow_outflow()
    piv = data.pivot(index="date_start", columns="measure_code", values="value")
    positive = int(((piv["ADHD007"] - piv["ADHD006"]) > 0).sum())
    _title(
        "Monthly inflow and outflow",
        "ADHD007 (new referrals received) against ADHD006 (referrals closed). New referrals exceeded "
        f"closures in {positive} of the {len(piv)} months shown. New referrals rose from about 16,000 a "
        "month at the end of 2024 to over 38,000 in September 2026, while closures stayed between "
        "about 11,000 and 28,000.",
    )
    fig = px.line(
        data, x="date_start", y="value", color="flow", markers=True,
        color_discrete_map={"New referrals received (inflow)": "#C62828",
                            "Referrals closed (outflow)": "#2E7D32"},
        labels={"date_start": "Month", "value": "Referrals per month", "flow": ""},
    )
    fig.update_traces(line=dict(width=2.5), marker=dict(size=7))
    _layout(
        fig,
        xaxis=plotly_axis_style(title_text="Month", tickformat="%b %Y"),
        yaxis=plotly_axis_style(title_text="Referrals per month", tickformat=","),
    )
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    _note(
        "Source: NHS England MI-ADHD, indicators ADHD006 and ADHD007, each month from the latest release "
        "that covers it."
    )


def _render_reconciliation():
    s = stock_vs_flow_summary()
    _title(
        "Stock vs flow reconciliation: the data quality finding",
        "If the list changed only through new and closed referrals, each month's change would equal "
        f"that month's net flow. It does not. From {s['start'].strftime('%B %Y')} to "
        f"{s['end'].strftime('%B %Y')} the open list grew by {s['change']:,.0f}, while net flow adds up "
        f"to {s['net_flow']:,.0f} ({s['explained_share']:.0%}). The other {s['unexplained']:,.0f} "
        f"({1 - s['explained_share']:.0%}) is not explained by the published flow indicators. The same "
        "test on the February 2026 release, as first published, found flows explained 17% of the growth "
        "from December 2024 to December 2025, leaving about 163,000 unexplained. Late and corrected "
        "submissions are a large part of the answer: see the revisions chart below. Forecasts built on "
        "MI-ADHD need to model this gap explicitly.",
    )

    data = chart_data_stock_vs_flow().dropna(subset=["observed_change"])
    fig = go.Figure()
    fig.add_trace(go.Bar(x=data["date_start"], y=data["observed_change"],
                         name="Observed change in open list", marker_color="#1F4E79"))
    fig.add_trace(go.Bar(x=data["date_start"], y=data["net_flow"],
                         name="Net flow (inflow minus outflow)", marker_color="#9BC2E6"))
    fig.update_layout(barmode="group")
    _layout(
        fig,
        xaxis=plotly_axis_style(title_text="Month", tickformat="%b %Y"),
        yaxis={**plotly_axis_style(title_text="Referrals", tickformat=","),
               "zeroline": True, "zerolinecolor": "#A0A0A0"},
    )
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    _note(
        f"Uses the {s['release'].replace('MI-ADHD ', '')} only, so revisions between releases do not "
        "enter the comparison. The gap between the bars each month is not explained by published flow "
        f'data. See <a href="{REPO}/02b_mi_adhd_2026_releases.ipynb" style="color: #1F4E79;">notebook 02b</a> '
        f'and, for the 2025 baseline, <a href="{REPO}/03_mi_adhd_eda.ipynb" style="color: #1F4E79;">notebook 03</a>, Chart 6.'
    )


def _render_combined_and_revisions():
    c = kpi_combined_estimate()
    _title(
        "Including community paediatrics, and how the figures get revised",
        "Mental health services are not the only place children wait. Until August 2026 NHS England also "
        "published the community paediatrics waiting list (CHS SitRep) as a proxy for children and young "
        "people waiting for an ADHD assessment. It includes other paediatric activity and no adults. Added "
        f"to the mental health figure from the same release, up to {c['value']:,} people may have been "
        f"waiting for an ADHD assessment in {c['date'].strftime('%B %Y')} ({c['mental_health']:,} in "
        f"mental health services and {c['community_paediatrics']:,} on community paediatrics lists). From "
        "November 2026 the community paediatrics figures are published only in the Community Health "
        "Services waiting list publication, so this combined estimate stops at June 2026.",
    )

    comb = chart_data_combined_estimate()
    fig = go.Figure()
    fig.add_trace(go.Bar(x=comb["date_start"], y=comb["mental_health"],
                         name="Mental health services (ADHD003)", marker_color="#1F4E79"))
    fig.add_trace(go.Bar(x=comb["date_start"], y=comb["community_paediatrics"],
                         name="Community paediatrics, proxy (ADHD008)", marker_color="#9BC2E6"))
    fig.update_layout(barmode="stack")
    _layout(
        fig, height=400,
        xaxis=plotly_axis_style(title_text="Month", tickformat="%b %Y"),
        yaxis=plotly_axis_style(title_text="People who may be waiting", tickformat=","),
    )
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    _note(
        "Both parts are taken from the same release for each month (February 2026 release to December "
        "2025, August 2026 release after that), which reproduces the totals NHS England published: "
        "735,157 for December 2025 and 959,662 for June 2026."
    )

    st.markdown(
        '<div class="ace-section-intro" style="margin-top: 1.5rem;">'
        "Each release republishes the previous 13 months, and later releases often change them. "
        "December 2025 was first published as 562,480 open referrals and is now 580,140 (+3.1%); "
        "October 2025 went from 534,980 to 584,540 (+9.3%). NHS England had flagged that one provider's "
        "data for November and December 2025 was incomplete. The newest months on this dashboard may "
        "be revised in the same way."
        "</div>",
        unsafe_allow_html=True,
    )
    rev = chart_data_revisions()
    fig2 = px.line(
        rev, x="date_start", y="value", color="release", markers=True,
        color_discrete_map={"Feb 2026": "#9BC2E6", "Aug 2026": "#3B6FA0", "Nov 2026": "#1F4E79"},
        category_orders={"release": ["Feb 2026", "Aug 2026", "Nov 2026"]},
        labels={"date_start": "Month", "value": "Open referrals", "release": "Release"},
    )
    fig2.update_traces(line=dict(width=2.2), marker=dict(size=6))
    _layout(
        fig2, height=400,
        xaxis=plotly_axis_style(title_text="Month", tickformat="%b %Y"),
        yaxis=plotly_axis_style(title_text="Open referrals as published", tickformat=","),
    )
    st.plotly_chart(fig2, use_container_width=True, config={"displayModeBar": False})
    _note(
        "Open referrals (ADHD003) for each month as printed in each of the three releases used here. "
        f'See <a href="{REPO}/02b_mi_adhd_2026_releases.ipynb" style="color: #1F4E79;">notebook 02b</a>.'
    )
