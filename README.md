# Revvel Atlas V4 — Commercial intelligence and expansion planning

## Deploy
Upload **app.py**, **smart_models.py**, **requirements.txt**, and **.streamlit/config.toml** to the existing GitHub repo, keeping the paths shown. All source data used by the app is embedded in app.py. No API key required. Streamlit Community Cloud entrypoint remains app.py. Use Python 3.11 or 3.12. Commit all files together; V4 app.py imports smart_models.py. The additional CSV and Markdown files are documentation/test evidence, not runtime inputs.

## Workspaces (13 primary components, including alternative views)
- Market intelligence: regional map, visitor composition, economic indicators/ML profiles.
- Digital commerce: grouped dot plot, payment heatmap, adoption barriers.
- Tourism and experiences: visitor opportunity scatter, historical/annual ML outlook, observed/ML monthly seasonality; Antigua only.
- Competition: documented capability matrix (table), expandable sources; not verified is not absent.
- Expansion planning: stacked market ranking/criterion contribution, scenario explorer (strategy matrix/historical ranks/robustness). Optional diligence evidence, automatic contextual actions, exportable market evaluation brief.
- Data and governance: availability matrix and coverage table. Data and model caveats.

## Local
`pip install -r requirements.txt`
`streamlit run app.py`

## Assignment alignment
Dashboard communicates evidence behind the solution; separate Expansion planning workspace processes user-defined priorities and returns ranked screening results and actionable evaluation brief. Three model-enabled views are accessible via controls; predictive models compare historical accuracy to naive benchmarks. Real public source observations only. No ticket demand forecast. Read MODEL_CARD.md, AUDIT.md (prior V3 audit), and test results. Model output files are generated estimates, not replacement observations.

## Before submission
Open the deployed app in an incognito browser; test all pages, mode switches, market pills and chart point selection, especially map; check desktop and mobile, missing Antigua survey values, historical years, zero weights, exports and optional diligence. Map basemap may require browser network access. No live browser or actual Streamlit interaction verification was possible in this environment. The application is a public-data demonstration; no confidential inputs, login or persistent storage.
