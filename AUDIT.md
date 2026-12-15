# Revvel Atlas | Dashboard audit and redesign decisions

## Baseline
Audited the supplied V2 app, not a later Work-mode branch or deployed site. Original embedded regional and Antigua data are preserved byte-for-byte. Regional grain is 66 country-year records, 2015–2025, 11 indicators. Existing model uses six criteria and four default strategies; scores are min–max normalized across six countries. Original cruise objective awards 10% to stay-over recovery; resident indicators also enter visitor objectives. These proxy choices were not justified by transaction data.

## Revised architecture
| Business decision | Workspace | Evidence and limitations |
|---|---|---|
| Where are potential audiences? | Market intelligence | Resident and visitor scale; economic context is secondary. |
| How do residents participate in commerce? | Digital commerce | ECTEL 2024 purchasing, channels, barriers, WhatsApp, travel products; five surveyed markets only. |
| Where could experiences grow? | Tourism & experiences | Segment-specific volume, recovery, trajectory; Antigua seasonality and partial directory leads. |
| What capabilities should Revvel investigate? | Competition | Four platforms; documented publisher claims, not hands-on benchmarking or feature absence. |
| What should we investigate first? | Expansion planning | Six-country relative screening, weight/criterion/normalization sensitivity, historical comparison, due diligence and brief export. |
| Can the evidence be trusted? | Data & governance | Source coverage, years, missingness, raw data exports. |

## Scoring changes
Criteria order: working-age population, GDP per capita, internet access, stay-over volume, cruise volume, stay-over recovery, cruise recovery. Weights are proposed preferences, not estimated model coefficients or approved Revvel strategy.
- Balanced: 25/10/15/20/20/5/5.
- Domestic: 60/15/25/0/0/0/0.
- Stay-over: 0/0/0/70/0/30/0.
- Cruise: 0/0/0/0/70/0/30.
Recovery is percentage change since 2019. Default six-market model uses complete common-year internet access (2024 for a 2025 snapshot). Zero-weight criteria do not affect the result or block scoring. Two normalization options (min–max and percentile rank), constant criteria score 50, all active criteria must be finite. Historical scores normalize within each year's universe, not on a single absolute scale. Robustness includes weight perturbations, omitted criteria and alternate normalization; ties count for each co-leader, not probability. User can override defaults. Correlated size and growth criteria remain a modeling limitation; actual expenditure, costs, supply, demand and operational feasibility are unavailable.

A separate domestic 2024 experiment compares access vs purchasing using identical five-market samples and weights. Antigua is excluded from both; no imputing or combining unequal samples. In that experiment St. Kitts and Nevis moves from rank 5 to 2. This is a sensitivity demonstration, not an improved demand prediction.

## Added evidence
ECTEL DIS 2024, released January 2026. Source: https://www.ectel.int/wp-content/uploads/2026/01/Digital-Inclusion-Survey.pdf. Printed pages 80, 82, 84–86. Figure 7.9c order activity is a separate item from Figure 7.10; recent purchase is 100 minus the Figure 7.10 None share, among surveyed internet users. Figure 7.11 payment channels among online purchasers; Figure 7.12 barriers among non-purchasers; Figure 7.13 WhatsApp among social-media respondents. Multiple responses can overlap; never add them as exclusive categories. Saint Lucia in-person barrier uses figure/table 36.3%, not contradictory narrative 36.8%. Text extraction was available; PDF screenshot retrieval failed. Values manually transcribed. Original provider and experience observations are partial December 2026 snapshots; 54 provider records (DMA 6, VCT 48) and 13 experience records (VCT). Not verified current inventory, not comparable market coverage.

Competitor descriptions from public pages reviewed December 14, 2026: Revvel (App Store and existing marketplace snapshot), Go2Fete (features and FAQ), TiketCaribbean (homepage) and Eventbrite (organizer overview). Exact source URLs in app. Unknown features, country coverage, fees, FX, settlement and operational suitability require further investigation.

## Feasibility
Six evidence gates: demand, partner pipeline, payment and settlement, legal/operating requirements, delivery capability, investment case. Statuses are user-entered, not independently verified; a validated gate needs a note. Blocker takes precedence. Even complete gates only progress to management review. No invented feasibility score or entry recommendation. The downloadable Markdown brief records assumptions, scores, source years, notes and required actions. No confidential data on public demonstration.

## Design and implementation
Replaced playful heart favicon with custom drawn R monogram. Neutral canvas, dark executive headings, muted section separators, white analytical cards, restrained pink, a separate due diligence surface and top padding fix. Actual browser appearance and responsive interactions not verified because Streamlit is unavailable and install failed due to DNS/network. The package is deployable source, not a verified production release. Authentication, shared durable notes and company authorization are future work. No live deployment was modified.
