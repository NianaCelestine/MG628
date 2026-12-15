# Release review

## Audit and changes

Baseline commit effd5ed in NianaCelestine/MG628 matched the saved V2 source after incorporating the deployed padding override. The live site showed a large gap above the identity, a pilot badge, a split heading and year row, and separate interaction rows above the metrics. The repository stored its theme at the root. Overlapping CSS rules made the top spacing depend on selector precedence. The old workspace reset focus on navigation and year changes. Decision downloads omitted the active weights and indicator dates.

- Moved the theme to .streamlit, reserved toolbar space once and consolidated branding and navigation. A dark summary, white controls, neutral analysis area and teal interpretation bands separate decisions from inputs. Replaced the heart with a custom R.
- Separated source extracts, model, plotting and presentation. Preserved the original CSV bytes and original output columns. Added year-over-year totals for the same group, market profiles, a comparison against the runner-up, actual scenario allocations and a portfolio feasibility check. Very small changes appear as absolute counts to avoid rounding to negative zero. Incomplete prior-year totals are flagged.
- Kept the six-market min–max method, benefit direction, weights, 2019 bases, reporting rules, tie handling and deterministic sensitivity design unchanged. Added a guard against scoring fewer than six countries and rejecting nonfinite values. The four preset scores and per-factor points accompany each evaluation.
- Kept commercial assumptions separate from evidence. No marketplace or directory counts enter the model. No new costs, new national records, APIs or account integrations were added.

## Tests

Python 3.12, Streamlit 1.68.0, pandas 2.2.3, NumPy 2.3.5 and Plotly 6.9.0. The live site was inspected before the change. All new build tests used real local Streamlit sessions.

| Area | Observed result |
|---|---|
| Baseline parity | Exact original strings for 66 country-years and 4,000 Antigua rows. Matching features for 2022 through 2025, normalization and the 24 monthly index values across two periods. |
| Ranking | Exact scores, ranks, contribution matrices and weights for four presets and two boundary/custom allocations across four years. |
| Stability | Exact summaries and individual scenario rows across 120 runs, using steps of 5, 10, 15, 20 and 30 percentage points. |
| Input checks | Rejected zero, negative, wrong-length and nonfinite allocations, partial universes and missing criterion values. A constant criterion received 50. Empty limits and negative resource inputs were rejected. |
| Responsive layout | Chromium at 1440×900, 1280×800, 768×1024 and 390×844. Five pages at each size. The brand started about 72 px from the top below a 60 px toolbar. No page overflow or out-of-bounds controls detected. Wide tables scroll locally. |
| Linked charts | Selected Saint Lucia by clicking a bar, retained 604,378 residents in Highlight, filtered to 180,149 residents, exported its profile and cleared the selection. The 2022 indexed cruise line split at the missing 2021 observation. Planning retained all six markets. |
| State and keyboard | Switched objectives, increased the domestic working-age priority from 45 to 46 by keyboard, navigated away and back, restored the preset, changed the sensitivity step and reached the all-zero error. |
| Resource check | Verified both over-capacity and feasible states with temporary UI inputs. Checked the residual amounts in the export. No test inputs are packaged as market observations or defaults. |
| Downloads | Verified profile, evaluation, scenario, portfolio, filtered evidence and both complete source downloads. Recomputed scenario scores from exported allocations. Both full source downloads matched original bytes. |
| Accessibility | Primary action on white 6.22:1, supporting text on white 7.24:1, pink scope on dark 8:1. Tested keyboard sliders and mobile touch emulation. No formal assistive technology certification. |
| Performance | First plot appeared in about 2.5 seconds in a local mobile emulation run. Cached source parsing, seasonality and bounded sensitivity results. Export actions bypass script reruns. No hosted latency or concurrent-load benchmark. |

An early browser run exposed a Plotly selection failure with bar text and select drag mode. Labels now use annotations and pointer clicks use event selection. On a touch device, use market buttons or tap a chart mark again after its tooltip appears.

## Before wider use

- Repeat the smoke test in Community Cloud after approval. The branch has not replaced the live app. Test physical iOS and Android devices, Safari and screen readers. Check box and lasso workflows separately.
- Confirm hosting access restrictions before using sensitive budgets. The portfolio check assumes additive resource estimates for one period and has no shared-cost model or saved plans.
- Confirm brand approval, refresh official statistics on a documented schedule and record revisions. Recover original source retrieval dates where available. Assess alternative weights with operators, then validate against authorized ticket data and audited supplier coverage before using scores for investment decisions.
