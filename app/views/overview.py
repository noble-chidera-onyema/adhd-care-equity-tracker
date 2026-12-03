"""
app/views/overview.py: Overview view.

Copyright (c) 2026 Noble Chidera Onyema. All Rights Reserved.
"""

import plotly.express as px
import streamlit as st

from data.loader import (
    chart_data_open_referrals_by_band,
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
    st.markdown(
        '<div class="ace-section-intro">'
        'Open referrals in NHS mental health services that may be for an ADHD assessment, at the end '
        'of each month from December 2024 to the latest published month, split by how long each has '
        'been waiting. The 104+ weeks band grew fastest, both in number and as a share of the list. '
        'Part of the overall rise is a recording effect rather than new demand: the list jumped by about '
        '83,000 in February 2025, when net new referrals that month were under 2,000.'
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
        'Source: NHS England MI-ADHD (February 2026 release), indicators ADHD003a to ADHD003d summed across age groups. '
        'Matches the official December 2025 figure of 562,480 (see '
        '<a href="https://github.com/noble-chidera-onyema/adhd-care-equity-tracker/blob/main/notebooks/02_mi_adhd_ingestion.ipynb" '
        'style="color: #1F4E79;">notebook 02</a>). NHS England notes that this count includes some '
        'referrals for other conditions such as dyslexia and Tourette syndrome, that some people stay on '
        'the list after diagnosis, and that one provider\'s November and December 2025 data is incomplete.'
        '</div>',
        unsafe_allow_html=True,
    )
