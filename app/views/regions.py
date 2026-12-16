"""
app/views/regions.py: Regions and ICBs view.

Compares the seven NHS regions and the 36 integrated care boards (ICBs) on
open referrals per 1,000 registered patients, the share waiting 104 weeks or
more, the share with no first contact, and closures per 100 new referrals.

Copyright (c) 2026 Noble Chidera Onyema. MIT licence, see LICENSE.
"""

import pandas as pd
import plotly.express as px
import streamlit as st

from data.loader import (
    geo_equity_table,
    geo_unassigned,
    plotly_axis_style,
    PLOTLY_FONT,
    INK,
)

REPO = "https://github.com/noble-chidera-onyema/adhd-care-equity-tracker/blob/main/notebooks"
NOTE_STYLE = "font-size: 0.8rem; color: #555555; margin-top: 0.5rem; line-height: 1.5;"


def render():
    icb = geo_equity_table("icb")
    region = geo_equity_table("region")
    _render_caveats(icb)
    _render_regions(region)
    _render_icb_rates(icb)
    _render_icb_waits(icb)
    _render_table(icb)


def _note(html):
    st.markdown(f'<div style="{NOTE_STYLE}">{html}</div>', unsafe_allow_html=True)


def _title(text, intro):
    st.markdown(f'<div class="ace-section-title">{text}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="ace-section-intro">{intro}</div>', unsafe_allow_html=True)


def _render_caveats(icb):
    unassigned = geo_unassigned()
    latest = icb["date_start"].iloc[0]
    st.markdown(
        '<div class="ace-freshness" style="margin-top: 1.5rem;">'
        f'<strong>Read these comparisons with care.</strong> NHS England has published MI-ADHD by region '
        f'and ICB since May 2026; this page uses the November 2026 release ({latest.strftime("%B %Y")}). '
        'Rates use patients registered at a GP practice as the denominator. NHS England does not say '
        'whether a referral is assigned to the patient\'s ICB or the provider\'s, so the rates are '
        'indicative. Children assessed in community paediatrics are not counted at all, so an ICB that '
        'assesses most children there will show a low child rate. Every cell is rounded to the nearest '
        f'five, and {unassigned["value"]:,.0f} referrals could not be assigned to an ICB.'
        '</div>',
        unsafe_allow_html=True,
    )


def _render_regions(region):
    hi, lo = region.iloc[0], region.iloc[-1]
    longest = region.loc[region["share_104_plus"].idxmax()]
    _title(
        "NHS regions",
        f"{hi['name']} has the most open ADHD referrals for its size, {hi['per_1000']:.1f} per 1,000 "
        f"registered patients, against {lo['per_1000']:.1f} in {lo['name']}. {longest['name']} has the "
        f"largest share of its list open 104 weeks or more ({longest['share_104_plus']:.0%}).",
    )
    data = region.sort_values("per_1000")
    data = data.assign(text=data.apply(
        lambda r: f"{r['per_1000']:.1f}  ({r['share_104_plus']:.0%} open 104+ wks)", axis=1))
    fig = px.bar(
        data, x="per_1000", y="name", orientation="h", text="text",
        color_discrete_sequence=["#1F4E79"],
        labels={"per_1000": "Open referrals per 1,000 registered patients", "name": ""},
    )
    fig.update_traces(textposition="outside", cliponaxis=False, textfont=dict(color=INK, size=11))
    fig.update_layout(
        height=360, margin=dict(l=10, r=140, t=10, b=10),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font=PLOTLY_FONT,
        xaxis={**plotly_axis_style(title_text="Open referrals per 1,000 registered patients"),
               "range": [0, data["per_1000"].max() * 1.35]},
        yaxis=plotly_axis_style(title_text=""),
    )
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})


def _render_icb_rates(icb):
    hi, lo = icb.iloc[0], icb.iloc[-1]
    ratio = hi["per_1000"] / lo["per_1000"]
    _title(
        "Integrated care boards: how many are waiting",
        f"Open referrals per 1,000 registered patients range from {lo['per_1000']:.1f} in {lo['name']} "
        f"to {hi['per_1000']:.1f} in {hi['name']}, a {ratio:.1f}-fold difference. Some of that is real "
        "difference in demand and capacity, and some is recording: which providers submit to MHSDS, and "
        "whether children are seen in mental health services or community paediatrics. Switch between "
        "all ages, children and adults below.",
    )
    choice = st.radio(
        "Rate shown",
        ["All ages", "Children (0 to 17)", "Adults (18+)"],
        horizontal=True,
        key="regions_rate_choice",
        label_visibility="collapsed",
    )
    col = {"All ages": "per_1000", "Children (0 to 17)": "children_per_1000",
           "Adults (18+)": "adults_per_1000"}[choice]
    data = icb.sort_values(col)
    fig = px.bar(
        data, x=col, y="name", orientation="h",
        color="share_104_plus", color_continuous_scale="OrRd", range_color=[0, 0.55],
        hover_data={"open_referrals": ":,.0f", "share_104_plus": ":.0%", col: ":.1f", "name": False},
        labels={col: f"Open referrals per 1,000 registered patients ({choice.lower()})",
                "name": "", "share_104_plus": "Open 104+ weeks", "open_referrals": "Open referrals"},
    )
    fig.update_coloraxes(colorbar=dict(tickformat=".0%", title=dict(text="Open 104+<br>weeks"),
                                       thickness=12, len=0.5))
    fig.update_layout(
        height=920, margin=dict(l=10, r=10, t=10, b=10),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font=PLOTLY_FONT,
        xaxis=plotly_axis_style(title_text=f"Open referrals per 1,000 registered patients, {choice.lower()}"),
        yaxis={**plotly_axis_style(title_text=""), "tickfont": dict(size=10, color="#555555")},
    )
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    _note(
        "Bar colour shows the share of each ICB's open list that has been open 104 weeks or more. "
        "Denominators: NHS England, Patients Registered at a GP Practice, September 2026 (children 0 to 17, "
        "adults 18 and over). Source: NHS England MI-ADHD (November 2026 release), ICB file. See "
        f'<a href="{REPO}/02b_mi_adhd_2026_releases.ipynb" style="color: #1F4E79;">notebook 02b</a>.'
    )


def _render_icb_waits(icb):
    lo104, hi104 = icb.loc[icb["share_104_plus"].idxmin()], icb.loc[icb["share_104_plus"].idxmax()]
    lonc, hinc = icb.loc[icb["share_no_first_contact"].idxmin()], icb.loc[icb["share_no_first_contact"].idxmax()]
    _title(
        "Integrated care boards: how long, and whether anyone has been seen",
        f"The share of the list open 104 weeks or more runs from {lo104['share_104_plus']:.0%} "
        f"({lo104['name']}) to {hi104['share_104_plus']:.0%} ({hi104['name']}). The share with no "
        f"first contact runs from {lonc['share_no_first_contact']:.0%} ({lonc['name']}) to "
        f"{hinc['share_no_first_contact']:.0%} ({hinc['name']}). ICBs towards the top right have both "
        "long waits and few people seen. Bubble size is the number of open referrals.",
    )
    fig = px.scatter(
        icb, x="share_no_first_contact", y="share_104_plus", size="open_referrals",
        hover_name="name",
        hover_data={"open_referrals": ":,.0f", "per_1000": ":.1f",
                    "share_no_first_contact": ":.0%", "share_104_plus": ":.0%"},
        color_discrete_sequence=["#1F4E79"], size_max=40,
        labels={"share_no_first_contact": "Share of open list with no first contact",
                "share_104_plus": "Share of open list open 104+ weeks",
                "open_referrals": "Open referrals", "per_1000": "Per 1,000 patients"},
    )
    fig.update_traces(marker=dict(opacity=0.65, line=dict(width=1, color="#FFFFFF")))
    # Label the ICBs at the edges of the chart so it reads without hovering.
    edges = pd.concat([
        icb.nlargest(2, "share_104_plus"), icb.nsmallest(2, "share_104_plus"),
        icb.nlargest(1, "share_no_first_contact"), icb.nsmallest(1, "share_no_first_contact"),
    ]).drop_duplicates("geo_code")
    for _, r in edges.iterrows():
        fig.add_annotation(
            x=r["share_no_first_contact"], y=r["share_104_plus"], text=r["name"],
            showarrow=False, yshift=-16 if r["share_104_plus"] > 0.45 else 16,
            font=dict(size=10, color="#555555"),
        )
    fig.update_layout(
        height=480, margin=dict(l=10, r=10, t=10, b=10),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font=PLOTLY_FONT,
        xaxis=plotly_axis_style(title_text="Share of open list with no first contact", tickformat=".0%"),
        yaxis=plotly_axis_style(title_text="Share of open list open 104+ weeks", tickformat=".0%"),
    )
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    _note("Hover over a bubble to see the ICB. Source: NHS England MI-ADHD (November 2026 release), "
          "indicators ADHD003, ADHD003d and ADHD004.")


def _render_table(icb):
    _title(
        "All 36 ICBs",
        "Sorted by open referrals per 1,000 registered patients. Closures per 100 new referrals covers the "
        "last 12 months: below 100 means the list is growing faster than it is being cleared. Growth since "
        "last year is not shown, because several ICBs show rises of several hundred per cent that reflect "
        "providers starting to submit data rather than real change.",
    )
    t = icb[["name", "open_referrals", "per_1000", "children_per_1000", "adults_per_1000",
             "share_104_plus", "share_no_first_contact", "closed_per_100_new"]].copy()
    t["share_104_plus"] = t["share_104_plus"] * 100
    t["share_no_first_contact"] = t["share_no_first_contact"] * 100
    t.columns = ["ICB", "Open", "Per 1,000", "Children per 1,000",
                 "Adults per 1,000", "Open 104+ wks", "No contact", "Closed per 100 new"]
    st.dataframe(
        t,
        hide_index=True,
        use_container_width=True,
        height=min(38 * (len(t) + 1), 720),
        column_config={
            "ICB": st.column_config.TextColumn(width="medium"),
            "Open": st.column_config.NumberColumn(format="%d", help="Open referrals"),
            "Per 1,000": st.column_config.NumberColumn(format="%.1f", help="Open referrals per 1,000 registered patients, all ages"),
            "Children per 1,000": st.column_config.NumberColumn(format="%.1f", help="Ages 0 to 17"),
            "Adults per 1,000": st.column_config.NumberColumn(format="%.1f", help="Ages 18 and over"),
            "Open 104+ wks": st.column_config.NumberColumn(format="%.0f%%", help="Share of the ICB's open list open 104 weeks or more"),
            "No contact": st.column_config.NumberColumn(format="%.0f%%", help="Share of the ICB's open list with no first contact recorded"),
            "Closed per 100 new": st.column_config.NumberColumn(format="%.0f", help="Last 12 months"),
        },
    )
    _note("Source: NHS England MI-ADHD (November 2026 release), ICB file; GP registered patients, "
          "September 2026. Counts are rounded to the nearest five by NHS England.")
