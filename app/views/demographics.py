"""
app/views/demographics.py: Demographics view.

Four sections: age, gender and ethnicity of the open list, and the
disparity chart (CCO ADHD diagnosis shares vs Census 2021 child population shares).

Copyright (c) 2026 Noble Chidera Onyema. MIT licence, see LICENSE.
"""

import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from data.loader import (
    chart_data_gender_distribution,
    chart_data_age_distribution,
    chart_data_ethnicity_distribution,
    chart_data_ethnicity_disparity,
    plotly_axis_style,
    PLOTLY_FONT,
    INK,
)


def render():
    _render_age()
    _render_gender()
    _render_ethnicity()
    _render_disparity()


def _render_gender():
    st.markdown(
        '<div class="ace-section-title">Open list by gender</div>',
        unsafe_allow_html=True,
    )
    data = chart_data_gender_distribution()
    latest = data["date_start"].iloc[0]
    female = data.loc[data["sex"] == "female", "share"].sum()
    male = data.loc[data["sex"] == "male", "share"].sum()
    st.markdown(
        f'<div class="ace-section-intro">'
        f'Open ADHD referrals by gender at {latest.strftime("%B %Y")}. Women and girls are '
        f'{female:.0%} of the list and men and boys {male:.0%}. That fits the faster growth in '
        f'recorded diagnoses among women shown on the Trends page.'
        f'</div>',
        unsafe_allow_html=True,
    )
    data = data.copy()
    data["text"] = data.apply(lambda r: f"{r['value']:,.0f} ({r['share']:.1%})", axis=1)
    fig = px.bar(
        data.sort_values("value"),
        x="value",
        y="label",
        text="text",
        orientation="h",
        color_discrete_sequence=["#1F4E79"],
        labels={"value": "Open referrals", "label": ""},
    )
    fig.update_traces(textposition="outside", cliponaxis=False, textfont=dict(color=INK, size=11))
    fig.update_layout(
        height=320,
        margin=dict(l=10, r=100, t=10, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=PLOTLY_FONT,
        xaxis={**plotly_axis_style(title_text="Open referrals", tickformat=","),
               "range": [0, data["value"].max() * 1.25]},
        yaxis=plotly_axis_style(title_text=""),
    )
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    st.markdown(
        '<div style="font-size: 0.8rem; color: #555555; margin-top: 0.5rem; line-height: 1.5;">'
        'Source: NHS England MI-ADHD (November 2026 release), indicator ADHD003 by Gender breakdown.'
        '</div>',
        unsafe_allow_html=True,
    )


def _render_age():
    st.markdown(
        '<div class="ace-section-title">Open list by age group</div>',
        unsafe_allow_html=True,
    )

    data = chart_data_age_distribution()
    latest = data["date_start"].iloc[0]

    st.markdown(
        f'<div class="ace-section-intro">'
        f'Open ADHD referrals by age group at {latest.strftime("%B %Y")}. '
        f'Adults aged 25 and over make up just over half of the list '
        f'({data.loc[data["age_band_short"] == "25+", "share"].sum():.0%}), and children aged 5 to 17 '
        f'about a quarter. Children assessed in community paediatrics are not in this count.'
        f'</div>',
        unsafe_allow_html=True,
    )

    data = data.copy()
    data["label"] = data.apply(lambda r: f"{r['value']:,.0f} ({r['share']:.1%})", axis=1)

    fig = px.bar(
        data,
        x="age_band_short",
        y="value",
        text="label",
        color="age_band_short",
        color_discrete_sequence=px.colors.sequential.Teal[2:],
        labels={"age_band_short": "", "value": "Open referrals"},
    )
    fig.update_traces(
        textposition="outside",
        cliponaxis=False,
        textfont=dict(color=INK, size=12),
    )
    fig.update_layout(
        showlegend=False,
        height=440,
        margin=dict(l=10, r=10, t=30, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=PLOTLY_FONT,
        xaxis=plotly_axis_style(title_text=""),
        yaxis={
            **plotly_axis_style(title_text="Open referrals", tickformat=","),
            "range": [0, data["value"].max() * 1.22],
        },
    )
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

    st.markdown(
        '<div style="font-size: 0.8rem; color: #555555; margin-top: 0.5rem; line-height: 1.5;">'
        'Source: NHS England MI-ADHD (November 2026 release), indicator ADHD003 by Age Group breakdown. '
        'See <a href="https://github.com/noble-chidera-onyema/adhd-care-equity-tracker/blob/main/notebooks/02b_mi_adhd_2026_releases.ipynb" '
        'style="color: #1F4E79;">notebook 02b</a>.'
        '</div>',
        unsafe_allow_html=True,
    )


def _render_ethnicity():
    st.markdown(
        '<div class="ace-section-title">Open list by ethnicity</div>',
        unsafe_allow_html=True,
    )

    data = chart_data_ethnicity_distribution()
    latest = data["date_start"].iloc[0]

    unknown = data.loc[data["ethnicity_raw"] == "UNKNOWN", "share"].sum()
    not_stated = data.loc[data["ethnicity_raw"] == "Not stated", "share"].sum()

    st.markdown(
        f'<div class="ace-section-intro">'
        f'Open ADHD referrals by ethnicity at {latest.strftime("%B %Y")}. '
        f'These are raw counts; the next section compares groups with their share of the population. '
        f'"UNKNOWN" ({unknown:.1%}) and "Not stated" ({not_stated:.1%}) together cover '
        f'{unknown + not_stated:.1%} of the list, up from 32.4% in December 2025 (as first published). '
        f'Nearly half the list has no usable ethnicity, so per-capita analysis by ethnicity from MI-ADHD '
        f'is not possible; the disparity section below uses the Children\'s Commissioner report instead.'
        f'</div>',
        unsafe_allow_html=True,
    )

    data = data.copy()
    data["label"] = data.apply(
        lambda r: f"{r['value']:,.0f} ({r['share']:.1%})", axis=1
    )

    fig = px.bar(
        data,
        x="value",
        y="ethnicity_raw",
        text="label",
        orientation="h",
        color="value",
        color_continuous_scale="Teal",
        labels={"value": "Open referrals", "ethnicity_raw": ""},
    )
    fig.update_traces(
        textposition="outside",
        cliponaxis=False,
        textfont=dict(color=INK, size=11),
    )
    fig.update_coloraxes(showscale=False)
    fig.update_layout(
        height=max(440, 28 * data.shape[0] + 40),
        margin=dict(l=10, r=100, t=20, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=PLOTLY_FONT,
        xaxis={
            **plotly_axis_style(title_text="Open referrals", tickformat=","),
            "range": [0, data["value"].max() * 1.20],
        },
        yaxis=plotly_axis_style(title_text=""),
    )
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

    st.markdown(
        '<div style="font-size: 0.8rem; color: #555555; margin-top: 0.5rem; line-height: 1.5;">'
        'Source: NHS England MI-ADHD (November 2026 release), indicator ADHD003 by Ethnicity breakdown. '
        'The two separate unknown codes NHS England publishes ("UNKNOWN" and "Not Known") are combined. '
        'See <a href="https://github.com/noble-chidera-onyema/adhd-care-equity-tracker/blob/main/notebooks/02b_mi_adhd_2026_releases.ipynb" '
        'style="color: #1F4E79;">notebook 02b</a>; the December 2025 baseline is in '
        '<a href="https://github.com/noble-chidera-onyema/adhd-care-equity-tracker/blob/main/notebooks/03_mi_adhd_eda.ipynb" '
        'style="color: #1F4E79;">notebook 03</a>, Chart 4.'
        '</div>',
        unsafe_allow_html=True,
    )


def _render_disparity():
    st.markdown(
        '<div class="ace-section-title">The disparity finding: ADHD diagnoses vs population</div>',
        unsafe_allow_html=True,
    )

    data = chart_data_ethnicity_disparity()

    st.markdown(
        '<div class="ace-section-intro">'
        'Children\'s Commissioner October 2024 report, Table 12 (page 108): the share of children diagnosed '
        'with ADHD in community health services in 2022-23 and 2023-24, by ethnicity, against each group\'s '
        'share of England\'s child population (Census 2021, as given in the same table). Asian children are '
        'about 12% of children but 1.4% of ADHD diagnoses, roughly 9 to 1. Black and mixed-ethnicity '
        'children are also under-represented, while children recorded as "Other" are over-represented '
        '(14% against 3%). The report notes that the "Other" group includes some children from Sikh and '
        'Arab backgrounds, so recording practice may explain part of the gap. The shares are not '
        'population-weighted, and community data coverage is patchy across England. Bars are sorted with '
        'the most under-represented group at the top.'
        '</div>',
        unsafe_allow_html=True,
    )

    fig = go.Figure()
    fig.add_trace(go.Bar(
        y=data["ethnicity"],
        x=data["adhd_diagnosis_share"],
        orientation="h",
        name="Share of ADHD diagnoses (CCO 2024)",
        marker_color="#1F4E79",
        text=[f"{v:.1f}%" for v in data["adhd_diagnosis_share"]],
        textposition="outside",
        textfont=dict(color=INK, size=11),
        cliponaxis=False,
    ))
    fig.add_trace(go.Bar(
        y=data["ethnicity"],
        x=data["child_population_share"],
        orientation="h",
        name="Share of child population (Census 2021)",
        marker_color="#9BC2E6",
        text=[f"{v:.1f}%" for v in data["child_population_share"]],
        textposition="outside",
        textfont=dict(color=INK, size=11),
        cliponaxis=False,
    ))
    fig.update_layout(
        barmode="group",
        height=480,
        margin=dict(l=10, r=60, t=30, b=60),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=PLOTLY_FONT,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=-0.34,
            xanchor="left",
            x=0,
            title_text="",
            font=dict(size=12, color=INK),
        ),
        xaxis={
            **plotly_axis_style(title_text="Share of children", tickformat=".0f"),
            "ticksuffix": "%",
            "range": [0, max(data["child_population_share"].max(), data["adhd_diagnosis_share"].max()) * 1.18],
        },
        yaxis={**plotly_axis_style(title_text=""), "autorange": "reversed"},
    )
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

    st.markdown(
        '<div style="font-size: 0.8rem; color: #555555; margin-top: 0.5rem; line-height: 1.5;">'
        'Sources: Children\'s Commissioner for England, "Waiting times for assessment and support for '
        'autism, ADHD and other neurodevelopmental conditions" (October 2024), Table 12, page 108. '
        'Child population shares (Census 2021) are those given in the same table. See '
        '<a href="https://github.com/noble-chidera-onyema/adhd-care-equity-tracker/blob/main/notebooks/04_uk_neurodev_consolidation.ipynb" '
        'style="color: #1F4E79;">notebook 04</a>.'
        '</div>',
        unsafe_allow_html=True,
    )
