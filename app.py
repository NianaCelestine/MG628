"""Revvel Atlas | Streamlit entry point."""


import calendar
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import model as m
from charts import (
    visitor_treemap, recovery_gap, rank_ranges,
    PALETTE,
    NAMES,
    SHORT,
    TEAL,
    SLATE,
    S,
    draw,
    bars,
    stacked,
    trend,
    refresh,
    clear,
    opacity,
)

PAGES = [
    "Market Intelligence",
    "Tourism & Experiences",
    "Market Readiness",
    "Expansion Planning",
    "Data & Methodology",
]
LABELS = [
    "Residents 15–64",
    "GDP per capita",
    "Internet use",
    "Stay-over",
    "Cruise",
    "Stay-over recovery",
]
KEYS = list(m.CRITERIA)
KEEP = dict(persist_state="session")


def choose(label, opts, key, default=None, **kw):
    return st.pills(
        label,
        opts,
        key=key,
        default=opts[0] if default is None else default,
        required=True,
        wrap=True,
        **KEEP,
        **kw,
    )


def panel(key, title, sub=""):
    area = st.container(key="panel_" + key)
    area.subheader(title, anchor=False)
    if sub:
        area.caption(sub)
    return area


def export(label, data, name, primary=False):
    raw = data if isinstance(data, str) else data.to_csv(index=False)
    st.download_button(
        label,
        raw.encode(),
        name + ".csv",
        "text/csv",
        type="primary" if primary else "secondary",
        on_click="ignore",
    )


def band(scope, title, desc="", metrics=()):
    cells = "".join(
        f"<div><small>{a}</small><b>{b}</b><span>{c}</span></div>"
        for a, b, c in metrics
    )
    st.html(
        f'<section class="band"><div class="scope">{scope}</div><h1>{title}</h1><div class="desc">{desc}</div>'
        + (f'<div class="kpis">{cells}</div>' if cells else "")
        + "</section>"
    )


def advice(label, body):
    st.html(
        f'<section class="advice"><div class="eyebrow">{label}</div>{body}</section>'
    )


def market_pills(label, key, **kw):
    return st.pills(
        label, NAMES, selection_mode="multi", key=key, wrap=True, **KEEP, **kw
    )


def controls(plan=False):
    with st.container(key="controls"):
        with st.container(horizontal=True, vertical_alignment="bottom", gap="medium"):
            year = choose(
                "Comparison year",
                [2022, 2023, 2024, 2025],
                "year",
                2025,
                on_change=refresh,
            )
            if not plan:
                choose(
                    "Market selection",
                    ["Highlight", "Filter"],
                    "mode",
                    on_change=refresh,
                    help="Highlight keeps all totals. Filter limits descriptive charts and totals. Expansion scores always compare six markets.",
                )
            st.button("Clear markets", on_click=clear, disabled=not S.get("focus"))
        market_pills(
            (
                "Highlight candidates"
                if plan
                else "Markets · select here or click a chart mark"
            ),
            "focus",
            help="Use these buttons for multiple markets or keyboard access. On touchscreens a first tap may show the value. Tap again to select. On desktop, use the chart toolbar for box or lasso selection.",
            on_change=refresh,
        )
    return year


def change(v, hist, year, col, source):
    prior = hist[hist.year == year - 1][source]
    if prior.isna().any() or len(prior) != len(v) or not prior.sum():
        return "Prior year incomplete"
    rate = v[col].sum() / prior.sum() - 1
    delta = (
        f"{v[col].sum()-prior.sum():+,.0f}" if abs(rate) < 0.0005 else f"{rate:+.1%}"
    )
    return f"{delta} vs {year-1}"


def overview(v, hist, y, iy, regional):
    a, b = st.columns(2)
    with a, panel("ages", "Compare market scale"):
        choices={"Residents aged 15–64":"working_age","Stay-over arrivals":"stay","Cruise arrivals":"cruise"}
        metric=choose("Rank markets by",list(choices),"scale_metric")
        bars(v, choices[metric])
        st.caption(
            "Select a bar to inspect that market. Use the market buttons to compare several."
        )
    with b, panel("mix","Where visitors arrive","Area represents arrivals. Select a market tile to explore its stay-over and cruise mix. Use the path above the tiles to return."):
        visitor_treemap(v.sort_values("cruise",ascending=False))
    if S.focus:
        with st.container(key="market_detail"):
            st.subheader("Selected market comparison")
            measure=choices[metric]
            selected=v[v.market.isin(S.focus)].sort_values(measure,ascending=False)
            columns = st.columns(min(3, len(selected)))
            for index, (_, row) in enumerate(selected.iterrows()):
                columns[index % len(columns)].metric(row.market,f"{row[measure]:,.0f}",help=metric)
            st.caption(f"{metric} · {y}. Combined share of the six-market total: {selected[measure].sum()/regional[measure].sum():.1%}.")
    lead = v.loc[v.working_age.idxmax()]
    port = v.loc[v.cruise.idxmax()]
    advice(
        "Partner outreach",
        f"In {lead.market}, ask promoters how many recurring events they can list and how tickets sell today. "
        + (
            f"For {port.market}, "
            if port.market != lead.market
            else "For the same market, "
        )
        + f"check excursion capacity against ship schedules before treating {port.cruise:,.0f} passenger arrivals as a sales opportunity.",
    )
    with panel(
        "scatter",
        "Economic and digital access",
        f"GDP per capita in current US dollars ({y}) and internet use ({iy}). Circle area represents population.",
    ):
        g = go.Figure()
        for _, r in v.iterrows():
            g.add_scatter(
                x=[r.gdp],
                y=[r.internet],
                customdata=[[r.market, r.population]],
                name=SHORT[r.market],
                mode="markers",
                opacity=opacity(r.market),
                marker=dict(
                    size=40 * (r.population / v.population.max()) ** 0.5,
                    color=PALETTE[NAMES.index(r.market)],
                ),
                hovertemplate="%{customdata[0]}<br>US$%{x:,.0f} per capita<br>%{y:.1f}% online<br>%{customdata[1]:,} residents<extra></extra>",
            )
        g.update_xaxes(tickprefix="$", tickformat=",.0f", nticks=4)
        g.update_yaxes(ticksuffix="%")
        draw(g, "scatter", 345)


def tourism(v, hist):
    with panel("visitor", "Visitor arrivals over time"):
        with st.container(horizontal=True, gap="medium"):
            kind = choose("Travel type", ["Stay-over", "Cruise"], "kind")
            scale = choose("Trend view", ["Arrivals", "2019 = 100"], "scale")
        col = (
            "stay_over_arrivals" if kind == "Stay-over" else "cruise_passenger_arrivals"
        )
        if scale != "Arrivals":
            base = hist[hist.year == 2019].set_index("market")[col]
            hist = hist.assign(index=hist[col] / hist.market.map(base) * 100)
            col = "index"
        trend(hist, col, "tour")
        st.caption(
            ("An index of 110 means 10% above 2019. " if col == "index" else "")
            + "Gaps indicate missing reports. Arrivals count trips and can include repeat visitors."
        )
    top = v.loc[v.cruise_share.idxmax()]
    advice(
        "Experience distribution",
        f"Cruise accounts for {top.cruise_share:.1f}% of combined arrivals in {top.market}. Ask operators which tours fit port calls and how much inventory is available outside cruise-line agreements. For overnight visitors, test hotel referrals separately.",
    )
    with panel("recovery","Which visitor segment recovered faster?","Each line joins two changes from 2019 in the same market. Longer lines indicate a larger recovery gap. The dotted line marks the 2019 level."):
        recovery_gap(v)
    a,b=st.columns(2)
    with a, panel(
        "intensity",
        "Arrivals per resident",
        "Annual trips relative to the resident population",
    ):
        stacked(
            v,
            [
                ("Stay-over", v.stay_per_resident),
                ("Cruise", v.cruise_per_resident),
            ],
            "intensity",
            True,
            ".2f",
        )
    with b, panel(
        "share",
        "Cruise concentration",
        "Cruise share of stay-over and cruise arrivals",
    ):
        bars(v, "cruise_share", ".1f", "%")
    with panel(
        "season",
        "Antigua & Barbuda · seasonal planning",
        "Fixed national series, independent of market and year selections. Each year’s monthly average equals 100.",
    ):
        g = go.Figure()
        for i, (name, q) in enumerate(season().groupby("period")):
            g.add_scatter(
                x=[calendar.month_abbr[j] for j in q.month_num],
                y=q["index"],
                name=name,
                mode="lines+markers",
                line=dict(color=[SLATE, TEAL][i], dash=["dot", "solid"][i]),
            )
        g.add_hline(y=100, line_dash="dot")
        draw(g, "season", 280, False)
        st.caption(
            "December had the highest average index in both periods. Check December availability with local operators before scheduling promotions. Other islands may follow different patterns."
        )


def readiness(v, hist, d, y, iy):
    with panel("trajectory","How has economic and digital access shifted?",f"Open circles mark 2019. Filled circles show GDP per capita in {y} and internet use in {iy}. Movement right indicates higher nominal GDP per capita. Movement up indicates greater internet use."):
        initial=m.features(d,2019)
        g=go.Figure()
        for code,row in v.iterrows():
            start=initial.loc[code]
            g.add_scatter(x=[start.gdp,row.gdp],y=[start.internet,row.internet],name=SHORT[row.market],
                mode="lines+markers",line=dict(color=PALETTE[NAMES.index(row.market)],width=2),
                marker=dict(size=[9,13],symbol=["circle-open","circle"]),opacity=opacity(row.market),
                customdata=[[row.market,"2019"],[row.market,"Current comparison"]],
                hovertemplate="%{customdata[0]} · %{customdata[1]}<br>GDP per capita: US$%{x:,.0f}<br>Internet use: %{y:.1f}%<extra></extra>")
        g.update_xaxes(title="GDP per capita (current US$)",tickprefix="$")
        g.update_yaxes(title="Residents using the internet",ticksuffix="%")
        draw(g,"trajectory",390)
    r = v.loc[v.internet.idxmax()]
    advice(
        "Digital ticketing",
        f"Internet use reached {r.internet:.1f}% in {r.market} in {iy}. Ask franchise candidates to test checkout completion and card acceptance before setting a digital sales target. GDP per capita cannot establish affordability.",
    )
    with panel(
        "trends",
        "Economic and digital trends",
        "Annual rates in percent. Mobile subscriptions are per 100 residents. Missing reports leave gaps.",
    ):
        opts = {
            "GDP growth": "gdp_growth_pct",
            "Internet use": "internet_users_pct",
            "Inflation": "inflation_pct",
            "Mobile subscriptions": "mobile_subscriptions_per_100",
        }
        opt = choose("Indicator", list(opts), "indicator", label_visibility="collapsed")
        trend(hist, opts[opt], "macro")
    for area, col, title, unit in zip(
        st.columns(2),
        ["mobile_subscriptions_per_100", "inflation_pct"],
        ["Mobile subscriptions", "Inflation"],
        [
            "Subscriptions per 100 residents can include multiple lines per person.",
            "Annual change in consumer prices (%)",
        ],
    ):
        yr = m.common_year(d, col, y)
        with area, panel(col, f"{title} · {yr}", unit):
            bars(hist[hist.year == yr], col, ".1f")


def profiles(v):
    q = v[v.market.isin(S.focus)] if S.focus else v
    with st.expander("Market profiles and comparison export", expanded=bool(S.focus)):
        st.caption(
            "Selected markets only when highlighted. Each row carries its internet reporting year."
        )
        if S.focus:
            for row in q.itertuples():
                st.write(
                    f"**{row.market}** · {row.working_age:,.0f} residents aged 15–64 · {row.internet:.1f}% online in {row.internet_year}. Stay-over arrivals changed by {row.recovery:+.1f}% and cruise arrivals by {row.cruise_recovery:+.1f}% from 2019 to {row.year}."
                )
        st.dataframe(
            q.rename(
                columns={
                    **m.CRITERIA,
                    "cruise_share": "Cruise share (%)",
                    "cruise_recovery": "Cruise change vs. 2019 (%)",
                    "stay_per_resident": "Stay-over trips per resident",
                    "cruise_per_resident": "Cruise trips per resident",
                    "year": "Comparison year",
                    "market": "Market",
                    "internet_year": "Internet year",
                    "population": "Population",
                    "gdp_growth_avg": "Mean GDP growth, last 3 years (%)",
                    "passengers_per_call": "Passengers per ship call",
                }
            ).round(2),
            hide_index=True,
        )
        export("Export market profiles", q.reset_index(), "Revvel_Atlas_profiles")


def reset():
    for key, val in zip(KEYS, m.PRESETS[S.objective]):
        S["w_" + key] = val


@st.cache_data(show_spinner=False, max_entries=64)
def evaluate(f, w, step):
    summary, detail = m.sensitivity(f, w, step)
    weights = pd.DataFrame.from_dict(
        dict(m.scenarios(f, w, step)),
        orient="index",
        columns=["scenario_pct_" + k for k in KEYS],
    )
    return summary, detail.join(weights, on="scenario")


def resource_check(r, y, meta):
    with st.expander("Check a portfolio against budget and staffing"):
        st.caption(
            "Enter whole US dollars and staff days for one planning period. Use only approved estimates. Inputs stay in this session and do not change rankings."
        )
        chosen = market_pills("Markets to investigate together", "bundle")
        if not chosen:
            return

        def number(label, key):
            return st.number_input(
                label,
                min_value=0,
                max_value=10**10,
                value=None,
                step=1,
                key=key,
                **KEEP,
            )

        a, b = st.columns(2)
        with a:
            budget = number("Available budget (USD)", "budget")
        with b:
            days = number("Available staff days", "days")
        rows = []
        for name in chosen:
            a, b = st.columns(2)
            with a:
                cost = number(name + " · USD", "cost" + name)
            with b:
                time = number(name + " · days", "time" + name)
            rows.append([name, cost, time])
        t = pd.DataFrame(rows, columns=["market", "USD", "Days"]).set_index("market")
        try:
            cash, staff = m.portfolio(t, budget, days)
        except ValueError as e:
            st.info(str(e))
            return
        ok = min(cash, staff) >= 0
        (st.success if ok else st.warning)(
            ("Within both limits." if ok else "Over capacity.")
            + f" Remaining budget USD {cash:,} · remaining staff days {staff:,}."
        )
        export(
            "Export portfolio check",
            t.join(r.set_index("market"))
            .reset_index()
            .assign(
                **meta,
                budget_USD=budget,
                staff_days=days,
                remaining_USD=cash,
                remaining_days=staff,
            ),
            "Revvel_Atlas_portfolio",
        )


def planning(f, y, iy):
    with panel(
        "priority",
        "Commercial objective",
        "Choose a starting allocation. Changing the objective restores its preset weights.",
    ):
        obj = choose(
            "Objective",
            list(m.PRESETS),
            "objective",
            on_change=reset,
            label_visibility="collapsed",
        )
        if "w_gdp" not in S:
            reset()
        cols = st.columns(3)
        w = []
        for i, key in enumerate(KEYS):
            with cols[i % 3]:
                w.append(st.slider(m.CRITERIA[key], 0, 100, key="w_" + key, **KEEP))
        with st.container(horizontal=True, vertical_alignment="center"):
            st.button("Reset weights", on_click=reset)
            if sum(w):
                st.caption(
                    "Effective shares · "
                    + "  /  ".join(f"{l} {z/sum(w):.1%}" for l, z in zip(LABELS, w))
                )
    if not sum(w):
        st.error("Raise at least one priority above zero to compare markets.")
        return
    r, c, n = m.rank(f, w)
    lead, second = r.index[:2]
    leaders = " / ".join(r[r["rank"] == 1].market)
    gap = r.score.iloc[0] - r.score.iloc[1]
    diff = c.loc[lead] - c.loc[second]
    best = diff.idxmax()
    weak = diff.idxmin()
    factors = dict(
        zip(
            KEYS,
            [
                "working-age population",
                "GDP per capita",
                "internet adoption",
                "stay-over arrivals",
                "cruise arrivals",
                "stay-over recovery since 2019",
            ],
        )
    )
    driver = (
        f"The largest advantage over {r.market.iloc[1]} comes from {factors[best]} ({diff.max():.1f} points)."
        if gap
        else "The leading markets are tied. Compare their underlying indicators."
    )
    if gap and diff.min() < 0:
        driver += f" {r.market.iloc[1]} leads on {factors[weak]} by {-diff.min():.1f} weighted points."
    tasks = dict(
        zip(
            KEYS,
            [
                "Request event calendars and promoter sales histories.",
                "Check local ticket prices and willingness to pay.",
                "Test mobile checkout and payment acceptance.",
                "Confirm bookable excursions and hotel referrals.",
                "Match port schedules to available excursion slots.",
                "Verify sustained growth against current operator bookings.",
            ],
        )
    )
    action = (
        tasks[c.loc[lead].idxmax()]
        if gap
        else "Validate the tied markets with local operators."
    )
    advice(
        "First for investigation · "
        + ("Adjusted priorities" if w != m.PRESETS[obj] else obj),
        f"<b>{leaders} · {r.score.iloc[0]:.1f} / 100</b> · {gap:.1f} points between the top two. {driver} {action}",
    )
    a, b = st.columns(2)
    with a, panel(
        "rank", "Candidate ranking", "Relative score out of 100 across all six markets"
    ):
        bars(r, "score", ".1f")
    with b, panel(
        "drivers",
        "Weighted contributions",
        "Each segment adds points to the total score.",
    ):
        stacked(
            r,
            [(l, c.loc[r.index, k]) for l, k in zip(LABELS, KEYS)],
            "drivers",
            fmt=".2f",
        )
    if S.focus:
        st.caption("Selected candidates · weighted points by criterion")
        st.dataframe(
            r[r.market.isin(S.focus)]
            .join(c)
            .rename(
                columns={
                    **dict(zip(KEYS, LABELS)),
                    "market": "Market",
                    "score": "Score",
                    "rank": "Rank",
                }
            )
            .round(2),
            hide_index=True,
        )
    with panel("risk", "How often does the leader change?"):
        step = choose(
            "Change one weight at a time (percentage points)",
            [5, 10, 15, 20, 30],
            "step",
            10,
        )
        summary, detail = evaluate(f, tuple(w), step)
        ss = summary.reset_index()
        top = summary.loc[r.market.iloc[0]]
        st.write(
            f"{r.market.iloc[0]} ranks first in {int(top.top_count)} of {int(top.scenarios)} comparisons, including the baseline. Its lowest position is {int(top.worst_rank)}."
        )
        losses = detail[(detail.market == r.market.iloc[0]) & (detail["rank"] > 1)]
        if not losses.empty:
            case = losses.scenario.iloc[0]
            st.caption(
                f"Example change · {case}. New leader · "
                + ", ".join(
                    detail[(detail.scenario == case) & (detail["rank"] == 1)].market
                )
            )
        st.caption(
            "Other weights adjust proportionally within a 100% total. Ties count for each leader. These tests measure sensitivity to assumptions, not likelihood of success."
        )
        st.caption("The span shows the highest and lowest rank under the tested weights. The diamond marks the current rank. A single point means the rank held throughout.")
        rank_ranges(summary,r)
        st.dataframe(
            ss.rename(
                columns=dict(
                    best_rank="Best rank",
                    worst_rank="Worst rank",
                    top_count="First places",
                    scenarios="Tests",
                    min_score="Low score",
                    max_score="High score",
                    market="Market",
                )
            ).round(2),
            hide_index=True,
        )
    with panel(
        "compare",
        "How the objective changes the shortlist",
        "Current priorities alongside the four original presets. Darker cells indicate higher screening scores.",
    ):
        matrix = pd.concat(
            [r.score] + [m.rank(f, ww)[0].score for ww in m.PRESETS.values()], axis=1
        )
        matrix.columns = ["Current", "Balanced", "Domestic", "Stay-over", "Cruise"]
        heatmap(matrix.rename(index=m.COUNTRIES))
    e = f.loc[r.index, KEYS].rename(columns=m.CRITERIA).join(r)
    e = e[["rank", "market", "score"] + list(m.CRITERIA.values())]
    with st.expander("Review indicators and scoring assumptions"):
        st.dataframe(e.round(2), hide_index=True)
        st.dataframe(pd.DataFrame(m.PRESETS, index=m.CRITERIA.values()))
    st.caption(
        "Before committing funds, verify operator capacity, competing platforms, local requirements and unit economics. The screen excludes sales and provider coverage."
    )
    meta = dict(
        year=y,
        internet_year=iy,
        objective=obj,
        step_pp=step,
        **dict(zip(["weight_pct_" + k for k in KEYS], n * 100)),
    )
    out = (
        e.join(c.add_prefix("points_"))
        .join(matrix.iloc[:, 1:].add_prefix("preset_score_"))
        .join(summary, on="market")
        .assign(
            **meta,
            comparison=driver,
            next_step_for_leader=action,
            scope="Six-market screening only. Verify costs, contracts and sales before investment.",
        )
    )
    with st.container(horizontal=True):
        export("Export market evaluation", out, "Revvel_Atlas_decision", True)
        export(
            "Export sensitivity scenarios",
            detail.assign(**meta),
            "Revvel_Atlas_sensitivity",
        )
    resource_check(r, y, meta)


def heatmap(matrix):
    html = (
        '<div class="matrix" tabindex="0"><table><thead><tr><th>Market</th>'
        + "".join(f"<th>{s}</th>" for s in matrix.columns)
        + "</tr></thead><tbody>"
    )
    for market, row in matrix.iterrows():
        html += f'<tr><th scope="row">{market}</th>'
        for x in row:
            bg, fg = [
                ("#f1f6f6", "#162133"),
                ("#d8ebe8", "#162133"),
                ("#a4d5ce", "#162133"),
                ("#226e69", "white"),
                ("#124741", "white"),
            ][min(4, int(x // 20))]
            html += f'<td style="background:{bg};color:{fg}">{x:.1f}</td>'
        html += "</tr>"
    st.html(html + "</tbody></table></div>")


def evidence(d):
    cols = list(d.columns[3:-1])
    counts = d[cols].count()
    band(
        "Regional sources   /   2015–2025",
        "Data & methodology",
        f"{len(d)} country-year records · {len(cols)} indicators · {counts.sum()/d[cols].size:.1%} reported",
    )
    with panel(
        "source",
        "Regional observations",
        "These filters apply only to the records and filtered download below.",
    ):
        markets = market_pills("Filter by market", "sourceMarkets") or NAMES
        period = st.slider(
            "Reporting years", 2015, 2025, (2015, 2025), key="period", **KEEP
        )
        q = d[d.market.isin(markets) & d.year.between(*period)].drop(columns="market")
        st.dataframe(q, hide_index=True, height=310)
        with st.container(horizontal=True):
            export(
                f"Export {len(q)} records", q, "Revvel_Atlas_filtered_evidence", True
            )
            export(
                "Full regional data",
                m.REGIONAL_CSV,
                "Revvel_Regional_Analytical_Dataset",
            )
            export(
                "Antigua monthly data",
                m.ANTIGUA_CSV,
                "Antigua_Monthly_Visitor_Arrivals_Clean",
            )
    with panel(
        "coverage",
        "Reporting coverage",
        "The common year is the latest year with reports from all six markets. Historical charts retain every available observation.",
    ):
        st.dataframe(
            pd.DataFrame(
                {
                    "Indicator": cols,
                    "Reported": counts.values,
                    "Expected": len(d),
                    "Coverage (%)": (counts.values / len(d) * 100).round(1),
                    "Latest common year": [m.common_year(d, c, 2025) for c in cols],
                }
            ),
            hide_index=True,
            height="content",
        )
    with panel("sources", "Sources and interpretation"):
        st.markdown(
            """**CARICOM** supplies annual stay-over arrivals, cruise passengers and ship calls. Combined arrivals count trips. Cruise share divides passenger arrivals by combined trips. Recovery compares each travel type with its own 2019 level.

**World Bank · World Development Indicators** supplies population (SP.POP.TOTL), ages 15–64 as a share of population (SP.POP.1564.TO.ZS), GDP per capita (NY.GDP.PCAP.CD), growth (NY.GDP.MKTP.KD.ZG), inflation (FP.CPI.TOTL.ZG), internet use (IT.NET.USER.ZS), mobile subscriptions (IT.CEL.SETS.P2) and remittances (BX.TRF.PWKR.DT.GD.ZS). The regional extract is Revvel_Regional_Analytical_Dataset_2015_2025.csv. Working-age estimates multiply population by its age share.

**Antigua and Barbuda Statistics Division** supplies Antigua_Monthly_Visitor_Arrivals_Clean.csv. Only complete years of Total visitors enter the chart. Monthly arrivals are divided by that year’s monthly mean and multiplied by 100, then averaged by month within each period.

**Commercial evidence gaps** include transaction records, event outcomes, customer behavior and verified inventory. Marketplace listings and provider directories have incomplete coverage. A missing listing cannot establish that a market lacks suppliers."""
        )
    with st.expander("How expansion scores and sensitivity tests work"):
        st.write(
            "Each criterion rewards higher values. The lowest of six markets scores 0 and the highest 100, with linear interpolation between them. Equal values across all six receive 50. The model stops on incomplete scoring inputs. Internet use takes the latest common year at or before the selected year."
        )
        st.write(
            "Each priority is divided by the sum of priorities. Adding the six weighted scores gives a relative screening score. The presets are planning assumptions. Tied markets share the best applicable rank. Tests clip changes to 0–100 and skip unchanged weights or cases with no remaining weight to redistribute. Scenario labels show the requested shift."
        )
        st.dataframe(pd.DataFrame(m.PRESETS, index=m.CRITERIA.values()))


@st.cache_data(show_spinner=False)
def season():
    return m.seasonality()


@st.cache_data(show_spinner=False)
def load(source):
    return m.load_data(source)


def main():
    icon = (m.ROOT / "atlas.svg").read_text()
    st.set_page_config(
        page_title="Revvel Atlas | Eastern Caribbean", page_icon=icon, layout="wide"
    )
    st.html(m.ROOT / "theme.css")
    S.setdefault("epoch", 0)
    with st.container(
        key="mast", horizontal=True, vertical_alignment="center", gap="medium"
    ):
        st.html(
            '<div class="brand"><div class="rv-mark">R</div><div><div class="rv-word">revvel<span> atlas.</span></div><div class="rv-sub">Caribbean market intelligence</div></div></div>',
            width="content",
        )
        page = choose("Workspace", PAGES, "nav", label_visibility="collapsed")
    accent, surface = [("#343238","#f3f2f0"),("#006b68","#d7eeeb"),("#594693","#eae3f6"),("#88531e","#fae8ca"),("#495765","#e4e8ec")][PAGES.index(page)]
    st.html(f"<style>:root{{--chapter:{accent};--section:{surface}}}</style>")
    d = load(m.REGIONAL_CSV)
    if page == PAGES[4]:
        evidence(d)
        return
    hero = st.empty()
    plan = page == PAGES[3]
    y = controls(plan)
    f = m.features(d, y)
    iy = int(f.internet_year.iloc[0])
    filtered = not plan and S.mode == "Filter" and S.focus
    v = f[f.market.isin(S.focus)] if filtered else f
    hist = d[d.market.isin(v.market) & d.year.le(y)]
    scope = f"Eastern Caribbean  /  {y}  /  {len(v)} of 6 markets"
    if S.focus:
        scope += (
            "  /  "
            + ("Filtered" if filtered else "Highlighted")
            + " · "
            + ", ".join(S.focus)
        )
    with hero.container():
        if page == PAGES[0]:
            fields = [
                ("Residents", "population", "population"),
                ("Residents aged 15–64", "working_age", "working_age"),
                ("Stay-over arrivals", "stay", "stay_over_arrivals"),
                ("Cruise passengers", "cruise", "cruise_passenger_arrivals"),
            ]
            history = hist.assign(
                working_age=hist.population * hist.working_age_population_pct / 100
            )
            band(
                scope,
                "Regional market overview",
                "Compare the resident base for event ticketing with visitor flows for bookable experiences.",
                [
                    (label, f"{v[col].sum():,.0f}", change(v, history, y, col, source))
                    for label, col, source in fields
                ],
            )
        elif plan:
            band(
                scope,
                "Expansion planning",
                f"Compare all six markets for franchise and partner outreach. Internet use reflects {iy}. Scores screen candidates and cannot forecast ticket sales.",
            )
        elif page == PAGES[1]:
            band(
                scope,
                "Tourism & experiences",
                "Compare overnight stays and cruise traffic to decide which distribution partners to approach.",
            )
        else:
            band(
                scope,
                "Market readiness",
                "Assess economic conditions and digital access. Each comparison uses its latest common reporting year.",
            )
    if plan:
        planning(f, y, iy)
        return
    if page == PAGES[0]:
        overview(v, hist, y, iy, f)
    elif page == PAGES[1]:
        tourism(v, hist)
    else:
        readiness(v, hist, d, y, iy)
    profiles(v)
    st.caption(
        "World Bank · CARICOM · National indicators cannot establish ticket demand. See Data & Methodology for coverage and assumptions."
    )


if __name__ == "__main__":
    try:
        main()
    except (ValueError, AssertionError, KeyError) as exc:
        st.error(
            f"Unable to complete this comparison. Check the source columns, reporting years and missing observations. {exc}"
        )
