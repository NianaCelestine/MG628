REVVEL ATLAS — strategic opportunity intelligence

Open terminal in the extracted folder and run:
  python -m pip install -r requirements.txt
  streamlit run app.py

The app embeds the project's two public source datasets; no additional upload or API key required.
For Streamlit Community Cloud: upload app.py and requirements.txt to a GitHub repository and choose app.py as the entry point.

The dashboard contains five tabs: market overview, tourism dynamics, market readiness, decision lab, evidence & methods.
The scoring method is a relative screening index across a fixed six-country comparison set. Weights are illustrative business assumptions. No sales or revenue prediction.

Validation: 19 calculation checks passed; the UI code and figure construction were exercised against a mock Streamlit interface. Actual Streamlit browser rendering was not tested because Streamlit was unavailable in the execution environment.
