"""Run with a trusted copy of the original MG628 app as the argument."""

import runpy, sys
import numpy as np
import pandas as pd
import model as m


def compare(a, b):
    if isinstance(a, tuple):
        for x, y in zip(a, b, strict=True):
            compare(x, y)
    elif isinstance(a, pd.DataFrame):
        pd.testing.assert_frame_equal(a, b, check_exact=True)
    else:
        np.testing.assert_array_equal(a, b)


def reject(fn, *args):
    try:
        fn(*args)
    except ValueError:
        return
    raise AssertionError("Expected validation failure")


def main(path):
    old = runpy.run_path(path)
    for name in ("REGIONAL_CSV", "ANTIGUA_CSV", "PRESETS", "CRITERIA"):
        assert old[name] == getattr(m, name)
    d = m.load_data()
    compare(d, old["load_data"]())
    compare(m.seasonality(), old["seasonality"]())
    assert len(d) == 66 and d.cruise_passenger_arrivals.isna().sum() == 1
    count = 0
    for y in range(2022, 2026):
        f = m.features(d, y)
        compare(f, old["features"](d, y))
        compare(m.normalize(f), old["normalize"](f))
        for w in [*m.PRESETS.values(), [1, 2, 3, 4, 5, 6], [100, 0, 0, 0, 0, 0]]:
            compare(m.rank(f, w), old["rank"](f, w))
            for step in [5, 10, 15, 20, 30]:
                compare(m.sensitivity(f, w, step), old["sensitivity"](f, w, step))
                count += 1
    assert f.internet_year.eq(2024).all()
    for invalid in ([0] * 6, [1] * 5, [-1] * 6, [np.nan] * 6, [np.inf] * 6):
        reject(m.rank, f, invalid)
    reject(m.normalize, f.iloc[:5])
    reject(m.normalize, f.assign(gdp=np.nan))
    assert m.normalize(f.assign(gdp=f.gdp.iloc[0])).gdp.eq(50).all()
    # Validation-only boundary inputs, never used in the market data.
    limits = pd.DataFrame({"USD": [0], "Days": [0]})
    assert m.portfolio(limits, 0, 0) == (0, 0)
    reject(m.portfolio, limits, None, 0)
    reject(m.portfolio, limits, -1, 0)
    print(
        f"Exact match for both sources, features, seasonality, 24 rankings and {count} sensitivity runs. Validation passed."
    )


if __name__ == "__main__":
    main(sys.argv[1])
