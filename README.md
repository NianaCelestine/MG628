# Revvel Atlas

Use this workspace to decide where to interview promoters, experience operators and franchise candidates. National indicators support initial screening. They do not establish demand, provider coverage or expected returns.

## Run and update

Use Python 3.12 for parity with the test environment. From the folder containing app.py, run

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

For Windows PowerShell, activate with `.venv\Scripts\Activate.ps1`. Keep the two CSV extracts, atlas.svg, theme.css, model.py and charts.py alongside app.py. Keep config.toml inside the hidden .streamlit directory. No secrets, hosted data services or API keys are required.

For the existing Community Cloud app, review the feature branch in NianaCelestine/MG628. Preview with the commands above, then merge only after acceptance. Keep main and app.py as deployment targets. Confirm the Cloud Python version supports the pinned Streamlit build. Check installation logs, reboot if the process retains old assets and verify the year, brand, market click and decision download. Revert the merge to restore the previous release. When updating manually, copy the entire extracted tree including .streamlit and remove the old root config.toml.

Streamlit 1.68.0 supplies session persistence, required and wrapping controls, and chart accessibility labels. This release narrows dependency ranges to the tested generation. Start with an empty browser session after updating. The public deployment has no new access controls. Use only nonsensitive planning inputs until Revvel approves restricted hosting. Widget values persist for a session and downloads are local to the operator.

## Analyst workflow

1. Compare resident scale and visitor mix. Click a mark to replace the focus (on a phone, tap twice if the first tap shows a tooltip) or use the pills to build a group. Highlight retains regional totals. Filter scopes charts and totals. The profile download follows the selected group in both modes.
2. Compare raw and indexed visitor trends. An index of 100 is the 2019 baseline. Review the actual reporting dates in Readiness before comparing markets.
3. Select a commercial objective in Expansion Planning. Its preset replaces custom priorities. Reset restores that preset. Each criterion contributes its normalized score times its effective weight. Focus never changes normalization. The heatmap compares the current allocation against unchanged presets.
4. Review the runner-up, the first-place count and the scenarios that change the leader. Sensitivity exports contain baseline weight percentages and the requested change in each scenario label. The scenario_pct columns give the actual percentages after clipping and redistribution.
5. Test a manually selected portfolio against both resource limits for the same period. A zero must be entered explicitly. The check sums the entered costs and days without optimizing or estimating them. Export assumptions before leaving the session.
6. Use Data & Methodology for source identifiers, independent record filters, coverage and both original extracts.

## Maintenance

Both CSVs preserve the previous app's embedded text byte for byte. Update only from reconciled source extracts. Preserve blanks, national identifiers, source units and 2019 denominators. A new reporting year also requires changes to model validation, year choices, evidence filters and this release's regression baseline. Restart after updating extracts. Never fill a missing report with zero.

To reproduce comparison tests from a Git checkout, run

```sh
git show effd5edd9118edb201627742d6dcc7e0769dd4cb:app.py > original_atlas.py
python regression.py original_atlas.py
```

The regression script runs the supplied Python file. Use the trusted original only.
