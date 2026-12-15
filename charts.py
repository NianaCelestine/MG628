"""Plotly views share a selection contract via market names in customdata."""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from model import COUNTRIES, CRITERIA

TEAL = "#007D78"
SLATE = "#777180"
PINK = "#e90d52"
PALETTE = ["#C51758","#6C55A3","#008A87","#E58B35","#4476B5","#9B697A"]
NAMES = list(COUNTRIES.values())
SHORT = dict(
    zip(
        NAMES,
        [
            "Antigua & B.",
            "Dominica",
            "Grenada",
            "St. Kitts & N.",
            "Saint Lucia",
            "St. Vincent & G.",
        ],
    )
)
S = st.session_state


def refresh():
    S.epoch += 1


def clear():
    S.focus = []
    refresh()


def pick(key):
    chosen = []
    for point in S[key].selection.points:
        data = point.get("customdata")
        if data and data[0] in NAMES and data[0] not in chosen:
            chosen.append(data[0])
    if chosen:
        S.focus = chosen
        refresh()


def opacity(m):
    return 1 if not S.get("focus") or m in S.focus else 0.28


TITLES = {
    **CRITERIA,
    "mix": "Stay-over and cruise arrivals",
    "scatter": "GDP per capita versus internet use by market",
    "tour": "Visitor history",
    "macro": "Readiness history",
    "season": "Antigua visitor seasonality",
    "drivers": "Weighted points by criterion",
    "score": "Relative score out of 100",
    "top_share": "Share of tests ranked first",
    "intensity": "Arrivals per resident",
    "cruise_share": "Cruise share of arrivals",
    "cruise_recovery": "Cruise change from 2019",
    "inflation_pct": "Annual inflation",
    "mobile_subscriptions_per_100": "Mobile subscriptions per 100 residents",
}


def draw(g, key, height=255, linked=True):
    g.update_layout(
        template="plotly_white",
        height=height,
        margin=dict(l=6, r=14, t=10, b=6),
        font=dict(family="Arial, sans-serif", size=12, color="#354155"),
        legend=dict(
            orientation="h",
            y=-0.19,
            x=0,
            font_size=11,
            itemclick=False,
            itemdoubleclick=False,
        ),
        hoverlabel=dict(bgcolor="#161d2a", font_color="white"),
        clickmode="event+select" if linked else "event",
        dragmode="pan" if linked else False,
    )
    g.update_xaxes(
        gridcolor="#e6eaee", automargin=True, nticks=5, zerolinecolor="#bac4ce"
    )
    g.update_yaxes(gridcolor="#e6eaee", automargin=True, zerolinecolor="#bac4ce")
    k = f"{key}_{S.epoch}" if linked else key
    st.plotly_chart(
        g,
        key=k,
        theme=None,
        width="stretch",
        alt=TITLES[key]
        + (". Use the market controls to select or filter." if linked else ""),
        config={
            "displayModeBar": "hover" if linked else False,
            "displaylogo": False,
            "modeBarButtonsToRemove": [
                "zoom2d",
                "zoomIn2d",
                "zoomOut2d",
                "autoScale2d",
                "toImage",
            ],
            "scrollZoom": False,
        },
        on_select=(lambda: pick(k)) if linked else "ignore",
    )


def bars(f, col, fmt=",.0f", suffix=""):
    a = f.sort_values(col)
    g = go.Figure(
        go.Bar(
            x=a[col],
            y=a.market.map(SHORT),
            orientation="h",
            customdata=[[m] for m in a.market],
            marker=dict(
                color=[PINK if m in S.focus else SLATE for m in a.market],
                opacity=[opacity(m) for m in a.market],
            ),
            hovertemplate="%{customdata[0]}<br>%{x:"
            + fmt
            + "}"
            + suffix
            + "<extra></extra>",
        )
    )
    for name, value in zip(a.market, a[col]):
        if pd.notna(value):
            g.add_annotation(
                x=value,
                y=SHORT[name],
                text=f"{value:{fmt}}{suffix}",
                showarrow=False,
                xanchor="left" if value >= 0 else "right",
                xshift=4 if value >= 0 else -4,
                font_size=12,
            )
    lo = min(0, a[col].min())
    hi = max(0, a[col].max())
    span = hi - lo or 1
    g.update_xaxes(
        range=[lo - 0.43 * span if lo < 0 else 0, hi + 0.54 * span], visible=False
    )
    g.update_yaxes(showgrid=False, type="category")
    g.update_layout(bargap=0.46, showlegend=False)
    draw(g, col, max(145, len(a) * 37))


def stacked(f, series, key, group=False, fmt=",.0f"):
    g = go.Figure()
    for i, (label, values) in enumerate(series):
        g.add_bar(
            x=values,
            y=f.market.map(SHORT),
            name=label,
            orientation="h",
            marker=dict(
                color=PALETTE[i] if len(series) > 2 else [PINK, SLATE][i],
                opacity=[opacity(m) for m in f.market],
            ),
            customdata=[[m] for m in f.market],
            hovertemplate="%{customdata[0]}<br>"
            + label
            + " · %{x:"
            + fmt
            + "}<extra></extra>",
        )
    g.update_layout(barmode="group" if group else "stack", bargap=0.38)
    g.update_yaxes(autorange="reversed", showgrid=False)
    draw(g, key, max(210, len(f) * 37 + 65) + (45 if len(series) > 2 else 0))


def trend(d, col, key):
    g = go.Figure()
    for m, a in d.sort_values("year").groupby("market"):
        g.add_scatter(
            x=a.year,
            y=a[col],
            mode="lines+markers",
            name=SHORT[m],
            customdata=[[m]] * len(a),
            opacity=opacity(m),
            connectgaps=False,
            line=dict(
                color=PALETTE[NAMES.index(m)],
                width=3 if m in S.focus else 2,
                dash=["solid", "dash", "dot", "dashdot", "solid", "longdash"][
                    NAMES.index(m)
                ],
            ),
            hovertemplate="%{customdata[0]} · %{x}<br>%{y:,.2f}<extra></extra>",
        )
    g.update_xaxes(tickformat="d", dtick=2)
    if col == "index":
        g.add_hline(y=100, line_dash="dot", line_color="#66778b")
    draw(g, key, 350)
