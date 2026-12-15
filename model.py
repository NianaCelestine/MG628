"""Regional comparison and fixed-universe scoring."""

from pathlib import Path
import io
import pandas as pd
import numpy as np

ROOT = Path(__file__).parent
REGIONAL_CSV = (ROOT / "regional.csv").read_bytes().decode()
ANTIGUA_CSV = (ROOT / "antigua.csv").read_bytes().decode()
COUNTRIES = {
    "ATG": "Antigua & Barbuda",
    "DMA": "Dominica",
    "GRD": "Grenada",
    "KNA": "St. Kitts & Nevis",
    "LCA": "Saint Lucia",
    "VCT": "St. Vincent & Grenadines",
}
CRITERIA = {
    "working_age": "Working-age population (estimated)",
    "gdp": "GDP per capita (US$)",
    "internet": "Internet adoption (%)",
    "stay": "Stay-over arrivals",
    "cruise": "Cruise passenger arrivals",
    "recovery": "Stay-over change vs. 2019 (%)",
}
PRESETS = {
    "Balanced expansion": [25, 20, 20, 15, 15, 5],
    "Domestic entertainment": [45, 25, 25, 3, 0, 2],
    "Stay-over experiences": [5, 10, 15, 45, 5, 20],
    "Cruise-oriented experiences": [5, 10, 10, 5, 60, 10],
}


def load_data(source=REGIONAL_CSV):
    d = pd.read_csv(io.StringIO(source))
    d["market"] = d.country_iso3.map(COUNTRIES)
    assert len(d) == 66 and not d.duplicated(["country_iso3", "year"]).any()
    assert set(d.country_iso3) == set(COUNTRIES) and set(d.year) == set(
        range(2015, 2026)
    )
    assert (
        d.population.gt(0).all() and d.internet_users_pct.dropna().between(0, 100).all()
    )
    assert d.working_age_population_pct.between(0, 100).all()
    for c in [
        "stay_over_arrivals",
        "cruise_passenger_arrivals",
        "cruise_ship_calls",
        "gdp_per_capita_usd",
        "mobile_subscriptions_per_100",
    ]:
        assert d[c].dropna().ge(0).all()
    return d


def common_year(d, col, asof):
    counts = d[d.year.le(asof)].groupby("year")[col].count()
    complete = counts[counts.eq(len(COUNTRIES))]
    if complete.empty:
        raise ValueError(f"No common reporting year for {col} through {asof}.")
    return int(complete.index.max())


def features(d, year=2025):
    a = d[d.year.eq(year)].set_index("country_iso3")
    b = d[d.year.eq(2019)].set_index("country_iso3")
    iy = common_year(d, "internet_users_pct", year)
    f = pd.DataFrame(index=a.index)
    f["market"] = a.market
    f["working_age"] = a.population * a.working_age_population_pct / 100
    f["gdp"] = a.gdp_per_capita_usd
    f["internet"] = d[d.year.eq(iy)].set_index("country_iso3").internet_users_pct
    f["stay"] = a.stay_over_arrivals
    f["cruise"] = a.cruise_passenger_arrivals
    f["recovery"] = (a.stay_over_arrivals / b.stay_over_arrivals - 1) * 100
    f["cruise_recovery"] = (
        a.cruise_passenger_arrivals / b.cruise_passenger_arrivals - 1
    ) * 100
    f["stay_per_resident"] = a.stay_over_arrivals / a.population
    f["cruise_per_resident"] = a.cruise_passenger_arrivals / a.population
    f["cruise_share"] = (
        a.cruise_passenger_arrivals
        / (a.cruise_passenger_arrivals + a.stay_over_arrivals)
        * 100
    )
    f["passengers_per_call"] = (
        a.cruise_passenger_arrivals / a.cruise_ship_calls.replace(0, np.nan)
    )
    f["population"] = a.population
    f["gdp_growth_avg"] = (
        d[d.year.between(year - 2, year)].groupby("country_iso3").gdp_growth_pct.mean()
    )
    f["year"] = year
    f["internet_year"] = iy
    return f


def normalize(f):
    if len(f) != 6 or set(f.index) != set(COUNTRIES):
        raise ValueError("Scoring requires all six markets.")
    x = f[list(CRITERIA)].astype(float)
    if not np.isfinite(x.to_numpy()).all():
        raise ValueError(
            "Incomplete scoring inputs; select a complete comparison year."
        )
    span = x.max() - x.min()
    return ((x - x.min()).div(span.replace(0, np.nan)) * 100).fillna(50)


def rank(f, weights):
    w = np.asarray(weights, dtype=float)
    if (
        w.shape != (len(CRITERIA),)
        or not np.isfinite(w).all()
        or (w < 0).any()
        or w.sum() <= 0
    ):
        raise ValueError("Choose nonnegative weights with a positive total.")
    w = w / w.sum()
    z = normalize(f)
    contrib = z.mul(w, axis=1)
    scores = contrib.sum(axis=1)
    r = pd.DataFrame(
        {
            "market": f.market,
            "score": scores,
            "rank": scores.rank(method="min", ascending=False).astype(int),
        }
    ).sort_values(["rank", "market"])
    return r, contrib, w


def scenarios(f, weights, delta):
    """Yield baseline and bounded priority changes in percentage points."""
    if not np.isfinite(delta) or not 0 < delta <= 100:
        raise ValueError("Choose a positive change up to 100 points.")
    _, _, w = rank(f, weights)
    w = w * 100
    tests = [("Baseline", w)]
    # Deterministic perturbations of one criterion at a time; proportional redistribution.
    for j, label in enumerate(CRITERIA.values()):
        for shift in [-delta, delta]:
            new = np.clip(w[j] + shift, 0, 100)
            remaining = w.copy()
            remaining[j] = 0
            if np.isclose(new, w[j]) or remaining.sum() == 0:
                continue
            remaining = remaining / remaining.sum() * (100 - new)
            remaining[j] = new
            tests.append((f"{label}: {shift:+g} pp (clipped)", remaining))
    return tests


def sensitivity(f, weights, delta=10):
    allr = []
    for name, ww in scenarios(f, weights, delta):
        rr, _, _ = rank(f, ww)
        rr = rr.assign(scenario=name)
        allr.append(rr.reset_index())
    detail = pd.concat(allr, ignore_index=True)
    summary = (
        detail.groupby("market")
        .agg(
            best_rank=("rank", "min"),
            worst_rank=("rank", "max"),
            min_score=("score", "min"),
            max_score=("score", "max"),
            top_count=("rank", lambda s: int(s.eq(1).sum())),
            scenarios=("rank", "size"),
        )
        .sort_values(["top_count", "best_rank"], ascending=[False, True])
    )
    return summary, detail


def seasonality():
    a = pd.read_csv(io.StringIO(ANTIGUA_CSV))
    a = a[a.origin_group_as_published.eq("Total visitors")].copy()
    a["date"] = pd.to_datetime(a.month)
    a["year"] = a.date.dt.year
    a["month_num"] = a.date.dt.month
    a = a[a.year.isin([2015, 2016, 2017, 2018, 2019, 2023, 2024, 2025])].copy()
    counts = a.groupby("year").visitor_arrivals.count()
    a = a[a.year.isin(counts[counts.eq(12)].index)]
    a["index"] = (
        a.visitor_arrivals / a.groupby("year").visitor_arrivals.transform("mean") * 100
    )
    a["period"] = np.where(a.year.le(2019), "2015–2019", "2023–2025")
    return a.groupby(["period", "month_num"], as_index=False)["index"].mean()


def portfolio(entries, budget, days):
    """Check a user-selected bundle in whole US dollars and staff days."""
    if entries.empty or entries.isna().any().any() or budget is None or days is None:
        raise ValueError("Enter both limits and an estimate for each selected market.")
    values = [budget, days, *entries.to_numpy().flatten()]
    if not all(np.isfinite(v) and 0 <= v <= 10**10 and int(v) == v for v in values):
        raise ValueError("Use nonnegative whole numbers up to 10 billion.")
    return budget - int(entries.USD.sum()), days - int(entries.Days.sum())
