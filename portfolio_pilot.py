"""Public-data-only portfolio pilot. No confidential data, upload, storage, or private model.
Prices are public advertised starting prices, not realized ticket sales.
"""
from itertools import combinations
import math
import pandas as pd
import numpy as np

# Public Revvel SVG catalogue, observed 2026-12-15. Fete classification is the
# publisher's Fetes section; other visible records are not assumed comparable.
SOURCE = "https://www.revveltix.com/vc"
SOURCE_DATE = "2026-12-15"
FETE_PRICES = (70,120,125,50,80,70,200,65,225,60,100,135,100,130,80,200,25,100)
OTHER_PRICES = (25,10,250,69,70,25)
CATEGORIES = ["Fete", "Festival", "Concert / live entertainment", "Brunch / lifestyle", "Community / fundraising", "Sport", "Business / conference", "Tour / experience", "Other"]
FIELDS = ["Prospect", "Category", "Advertised start (EC$)", "Average paid face value (EC$)",
          "Paid tickets - base", "Paid tickets - downside", "Fee-eligible value (%)",
          "Fixed direct cost (EC$)", "Cost per paid ticket (EC$)", "Team hours"]

def price_reference(category, start):
    # Never imply that prices cause sales or that other categories have matched samples.
    prices = FETE_PRICES if category == "Fete" else FETE_PRICES + OTHER_PRICES
    low, median, high = np.quantile(prices, [.25, .5, .75])
    return {"reference": "Published fete listings" if category == "Fete" else "All visible priced listings (mixed categories)",
            "n": len(prices), "q1": float(low), "median": float(median), "q3": float(high),
            "minimum": min(prices), "maximum": max(prices),
            "position": "Below middle range" if start < low else ("Above middle range" if start > high else "Within middle range")}

def assess(row, retained_rate):
    name = str(row["Prospect"]).strip()
    category = str(row["Category"])
    if not name or category not in CATEGORIES:
        raise ValueError("Name and category are required.")
    try:
        a,p,b,d,q,c,v,h = [float(row[k]) for k in FIELDS[2:]]
        rate = float(retained_rate)
    except (ValueError, TypeError, KeyError):
        raise ValueError("Complete every numerical input.")
    if not all(math.isfinite(x) and x >= 0 for x in (a,p,b,d,q,c,v,h,rate)):
        raise ValueError("Inputs must be finite and nonnegative.")
    if a <= 0 or p <= 0 or p < a or q > 100 or rate > 100 or d > b or not b.is_integer() or not d.is_integer():
        raise ValueError("Use positive prices (average at least advertised start), whole ticket counts, downside no greater than base, and rates from 0 to 100.")
    effective = q / 100 * rate / 100
    unit = p * effective - v
    ref = price_reference(category,a)
    return {"Prospect":name,"Category":category,"Advertised start (EC$)":a,"Reference":ref["reference"],
            "Price comparison":ref["position"],"Reference n":ref["n"],"Base ticket value":p*b,
            "Eligible ticket value":p*b*q/100,"Base revenue":p*b*effective,
            "Base direct cost":c+b*v,"Base contribution":b*unit-c,
            "Downside contribution":d*unit-c,"Worst modeled contribution":min(b*unit-c,d*unit-c),"Hours":h,
            "Break-even paid tickets":math.ceil(c/unit) if unit>0 else (0 if c==0 and unit==0 else None)}

def optimize(rows, budget, hours, max_per_category, objective):
    """Exhaustive exact subset search for up to 14 opportunities. Empty is valid."""
    if len(rows)>14 or not math.isfinite(budget) or not math.isfinite(hours) or min(budget,hours)<0 or max_per_category<1:
        raise ValueError("Use up to 14 prospects and valid constraints.")
    if objective not in ("Base contribution","Worst modeled contribution"):
        raise ValueError("Unknown objective.")
    best = (); best_key=(0.0,0.0,0.0,0)
    for size in range(1,len(rows)+1):
        for subset in combinations(range(len(rows)),size):
            cost=sum(rows[i]["Base direct cost"] for i in subset)
            effort=sum(rows[i]["Hours"] for i in subset)
            if cost>budget+1e-8 or effort>hours+1e-8: continue
            cats=[rows[i]["Category"] for i in subset]
            if any(cats.count(c)>max_per_category for c in set(cats)): continue
            score=sum(rows[i][objective] for i in subset)
            key=(round(score,8),-cost,-effort,-len(subset))
            if key>best_key: best,best_key=subset,key
    return list(best)

def render_portfolio(st, features, survey, year):
    st.markdown('<div class="rv-hero"><small>FUNCTIONAL PILOT · PUBLIC DEMONSTRATION</small><h2>Build a stronger event portfolio.</h2><p>Evaluate organizer-established prices, model partnership economics and select opportunities within your resources.</p></div>',unsafe_allow_html=True)
    st.warning("Public demonstration: enter hypothetical or publicly shareable planning assumptions only. Do not enter actual confidential agreements, internal exports, organizer costs or customer information. No confidential upload is enabled.")
    market=st.selectbox("Target expansion market",features.index.tolist(),format_func=lambda i:features.loc[i,"market"],key="pf_market")
    x=features.loc[market]
    a,b,c=st.columns(3)
    a.metric("Estimated residents aged 15–64",f"{x.working_age:,.0f}")
    b.metric("Stay-over arrivals",f"{x.stay:,.0f}")
    c.metric("Cruise arrivals",f"{x.cruise:,.0f}")
    st.caption(f"{year} public market evidence. Arrivals are visits, not ticket demand; the resident measure is not employment.")
    if market in survey.index and pd.notna(survey.loc[market,"purchase"]):
        st.caption(f"ECTEL 2024 recent online purchasing: {survey.loc[market,'purchase']:.1f}% of the relevant surveyed population; not Revvel conversion.")
    else:
        st.caption("Comparable ECTEL purchasing evidence unavailable for this market.")
    st.subheader("01 / Benchmark the organizer's advertised price")
    cat=st.selectbox("Reference event category",CATEGORIES,key="pf_reference_cat")
    probe=st.number_input("Advertised starting price to compare (EC$)",min_value=0.01,value=100.0,step=5.0,key="pf_probe")
    ref=price_reference(cat,probe)
    a,b,c,d=st.columns(4)
    a.metric("Reference listings",ref["n"]); b.metric("25th percentile",f"EC${ref['q1']:,.0f}"); c.metric("Median",f"EC${ref['median']:,.0f}"); d.metric("75th percentile",f"EC${ref['q3']:,.0f}")
    st.write(f"**{ref['position']}.** {ref['reference']} in St. Vincent and the Grenadines.")
    st.caption(f"Source: {SOURCE} · observed {SOURCE_DATE}. 24 visible priced records of 25 reported upcoming events; 18 explicitly listed as fetes. Other category comparisons use the heterogeneous catalogue only. Advertised starting prices are not average paid prices, sell-through, willingness to pay or proven success. Transfer to another market requires validation.")
    st.subheader("02 / Configure prospective partnerships")
    st.caption("Use separate event rows for one common planning period. Prices are organizer inputs, not a pricing recommendation. Base and lower-volume ticket quantities, costs, and revenue rate are user assumptions, not historical records.")
    if "pf_template" not in st.session_state:
        st.session_state.pf_template=pd.DataFrame([["Scenario A (illustrative)","Fete",70.,90.,300,150,60.,100.,0.20,12.],
            ["Scenario B (illustrative)","Brunch / lifestyle",100.,120.,200,100,60.,120.,0.30,8.],
            ["Scenario C (illustrative)","Community / fundraising",25.,25.,400,200,30.,200.,0.25,6.]],columns=FIELDS)
    columns={"Prospect":st.column_config.TextColumn(required=True),"Category":st.column_config.SelectboxColumn(options=CATEGORIES,required=True)}
    for k in FIELDS[2:]:
        columns[k]=st.column_config.NumberColumn(k,min_value=0,required=True,step=1 if k.startswith("Paid tickets") else None)
    candidates=st.data_editor(st.session_state.pf_template,column_config=columns,num_rows="dynamic",hide_index=True,use_container_width=True,key="pf_editor")
    st.caption("These three starter rows are illustrative scenarios, not fabricated historical events. Replace or delete them. Do not enter private commercial information here.")
    a,b,c,d=st.columns(4)
    rate=a.number_input("Retained revenue rate (%)",min_value=0.,max_value=100.,value=3.,step=.5,key="pf_rate",help="Hypothetical retained share of fee-eligible ticket value; not a Revvel contract rate.")
    budget=b.number_input("Direct cost budget (EC$)",min_value=0.,value=600.,step=100.,key="pf_budget")
    hours=c.number_input("Available team hours",min_value=0.,value=18.,step=1.,key="pf_hours")
    concentration=d.number_input("Max partnerships per category",min_value=1,max_value=14,value=2,step=1,key="pf_concentration")
    objective=st.radio("Optimization objective",["Worst modeled contribution","Base contribution"],horizontal=True,key="pf_objective")
    rows=[]; errors=[]
    if len(candidates)>14:
        st.error("Limit the scenario to 14 rows for exact optimization.");return
    for idx,row in candidates.iterrows():
        if pd.isna(row["Prospect"]) or not str(row["Prospect"]).strip(): continue
        try: rows.append(assess(row,rate))
        except ValueError as exc: errors.append(f"Row {idx+1}: {exc}")
    if errors:
        st.error(" ".join(errors));return
    if not rows:
        st.info("Enter at least one complete prospect to evaluate.");return
    st.subheader("03 / Recommended portfolio")
    selected=optimize(rows,budget,hours,concentration,objective)
    picked=[rows[i] for i in selected]
    total=lambda k:sum(r[k] for r in picked)
    a,b,c,d=st.columns(4)
    a.metric("Partnerships selected",len(picked)); b.metric("Base contribution",f"EC${total('Base contribution'):,.0f}"); c.metric("Downside contribution",f"EC${total('Downside contribution'):,.0f}"); d.metric("Direct costs / budget",f"EC${total('Base direct cost'):,.0f} / {budget:,.0f}")
    st.caption(f"Team hours: {total('Hours'):g} / {hours:g}. Optimizes {objective.lower()} exactly across all subsets; worst modeled contribution means the lesser of the two scenarios. Empty portfolio is valid. Shared overhead, taxes, refunds and unentered costs are excluded. Contribution is not net profit.")
    output=pd.DataFrame([{**r,"Decision":"Prioritize for validation" if i in selected else "Hold / reassess"} for i,r in enumerate(rows)])
    if not selected: st.info("No feasible positive-contribution portfolio under the selected objective. Review costs, sales assumptions and resource limits; do not commit based on this result.")
    st.dataframe(output[["Prospect","Category","Decision","Price comparison","Base revenue","Base direct cost","Base contribution","Downside contribution","Worst modeled contribution","Break-even paid tickets","Hours"]],hide_index=True,use_container_width=True)
    if picked:
        st.markdown("**Outreach and validation priorities**")
        for r in sorted(picked,key=lambda r:r[objective],reverse=True):
            st.write(f"- **{r['Prospect']}**: verify organizer price tiers and paid-ticket allocation; validate fee eligibility and actual support costs; confirm local demand before commitment.")
    st.markdown("**Market-specific validation:** use local organizer research and public visitor/resident evidence to validate the intended audience; test localized channels and payment access. Do not extrapolate St. Vincent catalogue prices into demand forecasts.")
    report=pd.DataFrame(output).assign(target_market=x.market,reporting_year=year,source=SOURCE,observed_on=SOURCE_DATE,scenario_only=True,retained_rate=rate,budget=budget,hours_limit=hours,objective=objective,category_limit=concentration)
    st.download_button("Export partnership action plan",report.to_csv(index=False).encode("utf-8"),"atlas_public_portfolio_scenario.csv","text/csv",type="primary",key="pf_export")
