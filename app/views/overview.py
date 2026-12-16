"""
app/views/overview.py: Overview view.

Copyright (c) 2026 Noble Chidera Onyema. MIT licence, see LICENSE.
"""

import plotly.express as px
import streamlit as st

from data.loader import (
    chart_data_open_referrals_by_band,
    kpi_open_referrals,
    plotly_axis_style,
    PLOTLY_FONT,
    WAITING_BAND_ORDER,
    WAITING_BAND_COLOURS,
)


def render():
    st.markdown(
        '<div class="ace-section-title">Open ADHD referrals by waiting band, England</div>',
        unsafe_allow_html=True,
    )
    k = kpi_open_referrals()
    st.markdown(
        '<div class="ace-section-intro">'
        'Open referrals in NHS mental health services that may be for an ADHD assessment, at the end '
        f'of each month from December 2024 to {k["date"].strftime("%B %Y")}, split by how long each has '
        f'been open. The list reached {k["value"]:,} in {k["date"].strftime("%B %Y")}, up from '
        f'{k["year_ago_value"]:,} a year earlier. Part of the rise is a recording effect rather than new '
        'demand: the list jumped by about 83,000 in February 2025, when net new referrals that month were '
        'under 2,000, and later releases have revised several months upwards as providers submitted late '
        'data (see Waiting Times).'
        '</div>',
        unsafe_allow_html=True,
    )

    data = chart_data_open_referrals_by_band()

    fig = px.area(
        data,
        x="date_start",
        y="value",
        color="band",
        category_orders={"band": WAITING_BAND_ORDER},
        color_discrete_map=WAITING_BAND_COLOURS,
        labels={"date_start": "Month", "value": "Open referrals", "band": ""},
    )
    fig.update_layout(
        height=480,
        margin=dict(l=10, r=10, t=10, b=60),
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
            font=dict(size=12, color="#1A1A1A"),
        ),
        hovermode="x unified",
        xaxis=plotly_axis_style(title_text="Month", tickformat="%b %Y"),
        yaxis=plotly_axis_style(title_text="Open referrals", tickformat=","),
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        config={"displayModeBar": False},
    )

    st.markdown(
        '<div style="font-size: 0.8rem; color: #555555; margin-top: 0.5rem; line-height: 1.5;">'
        f'Source: NHS England MI-ADHD, February, August and November 2026 releases, indicators ADHD003a to '
        f'ADHD003d summed across age groups. Each month comes from the latest release that covers it; '
        f'{k["date"].strftime("%B %Y")} matches the published {k["value"]:,} (see '
        '<a href="https://github.com/noble-chidera-onyema/adhd-care-equity-tracker/blob/main/notebooks/02b_mi_adhd_2026_releases.ipynb" '
        'style="color: #1F4E79;">notebook 02b</a>). NHS England notes that this count includes some '
        'referrals for other conditions such as dyslexia and Tourette syndrome, and that some people stay on '
        'the list after diagnosis.'
        '</div>',
        unsafe_allow_html=True,
    )
