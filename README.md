# Revvel Atlas 4.2.2 — Revvel icon

Includes the user-supplied Revvel icon (cropped to remove dark bands). Used as favicon and in compact header. Replace app.py and upload assets/revvel-icon.png; all other functionality is unchanged.

# Revvel Atlas 4.2.1 — interactive evidence explorer

Replace app.py only if already on 4.2.0. The Sources workspace now shows one indicator at a time, with actual country/year positions, availability, missing counts and latest complete reporting year. Default: least complete indicator. All six countries remain visible independently of global market filters. Existing models and data are unchanged.

# Revvel Atlas 4.2.0 — compact navigation and semantic color

## Deployment
Replace `app.py` and `.streamlit/config.toml` in your existing V4 repository. Keep `smart_models.py` and `requirements.txt`. Existing official assets, if supplied, should remain at `assets/revvel-logo.png` and `assets/revvel-icon.png`. The release footer identifies 4.2.0. Fresh deployments require all four deployment files. Run `streamlit run app.py`.

## Design changes
- Short workspace labels in a single compact header; reporting year, focus markets and selection behavior live in a closed Filters popover. Local chart controls remain adjacent to their charts.
- Raspberry pink (#E10D50) is an approximate Revvel-inspired accent based on the published RevvelTix App Store icon; not an official brand token. Charcoal (#211C22) for observed/reference information, plum (#65475D) for secondary comparison and neutral unselected markers, neutral gray for baselines, pale gray for missing observations, amber (#9A5B12) for attention. Pink also denotes the stay-over series and modeled estimates, with explicit chart labels/legends. Higher intensity on sequential charts means higher values, not necessarily better outcomes.
- Market colors are reserved for multiple overlapping series where identification matters; line patterns and symbols supplement color. Map, PCA and opportunity scatterplots use plum by default and pink for selected markets.
- Coverage uses a compact dot-unit display: one dot per expected country-year observation, sorted by completeness; the order of dots does not encode specific country/year. Exact missing records and latest comparable reporting years are still accessible. Amber marks below the proposed 95% completeness target, not data accuracy.
- All original datasets, scoring methodology, and three ML views retained.

## Validation and limits
Automated analytical tests and headless construction tests only. Streamlit is unavailable locally; actual browser layout, responsive behavior and callbacks remain unverified. The earlier external download failed; release 4.2.2 includes the user-supplied Revvel icon. The separate full wordmark is not included.
