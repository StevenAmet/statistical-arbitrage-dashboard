# Statistical Arbitrage & Algorithmic Trading Dashboard

**Author: Steven Amet**

An independent Python/Streamlit research project inspired by Ernest P. Chan's *Algorithmic Trading: Winning Strategies and Their Rationale* (Wiley, 2013). It uses log-price models and a separate execution engine; it does not reproduce Chan's MATLAB example or claim his historical returns.

**Live dashboard:** Pending first Streamlit Community Cloud deployment. Add the confirmed URL here after deployment.

## Features

- Dynamic two-ticker research using Yahoo Finance adjusted daily closes, a common-currency CSV, or explicitly synthetic demo prices.
- Five models: Kalman Filter, Rolling OLS, Fixed OLS, Bollinger ratio and Ornstein–Uhlenbeck spread (discrete AR(1) implementation).
- Training-only Engle–Granger cointegration, return correlation, descriptive residual ADF and half-life diagnostics.
- Pair scanner (up to 20 tickers), with conservative Benjamini–Yekutieli multiple-testing adjustment.
- Chronological training/holdout split; causal estimation and next-common-close execution; daily notional rebalancing, transaction fees and short borrowing costs.
- Returns, drawdown, Sharpe, Sortino, trade ledger, dynamic hedge beta and comparison charts.
- Deterministic research reporting (no LLM/API key), Excel export and automated engine tests.

## Run locally

Python 3.11 or 3.12 recommended.

```bash
pip install -r requirements.txt
streamlit run app.py
```

Run the tests with `pip install pytest` and `python -m pytest -q`.

## Deploy on Streamlit Community Cloud

1. Open https://share.streamlit.io/ and select Create app.
2. Select StevenAmet/statistical-arbitrage-dashboard, the `main` branch and `app.py` as the entry point.
3. Optionally request `statistical-arbitrage-dashboard-sa` as the custom subdomain, subject to availability.
4. Deploy and replace the pending dashboard link above with the confirmed live URL.

Subsequent pushes to the deployed branch automatically update the Streamlit app. GitHub Actions validates code and runs tests. A branch protection rule can require tests before merge; CI alone does not block deployment. Community Cloud is free subject to platform limits; no paid API or broker credentials are required. Yahoo Finance access can be rate-limited and its data terms should be checked for any redistribution or commercial use. CSV and demo modes avoid dependence on Yahoo.

## Methodology and limitations

The hedge model uses log prices, so beta is an approximate relative dollar hedge, not a share ratio. Kalman innovations are standardised by prediction variance. Rolling/OU models use prior observations; fixed OLS fits training data only. The holdout begins flat and signals execute at the following common close, with final liquidation. Positions are rebalanced daily. Costs include fees on each leg's turnover and constant daily short borrow; cash earns no interest. No margin calls, borrow availability constraints, market impact, FX conversion, or live execution. Common dates are used without filling missing prices; different exchange closing times can cause timing mismatch. Same quote currency only; GBp and GBP are treated as different units unless converted before CSV upload. Annualisation assumes 252 common sessions per year. The scanner ranks training results only; repeated holdout inspection creates selection bias. The fixed chronological holdout is not a full repeated walk-forward or nested optimisation. Synthetic data is not market evidence.

## Project structure

```text
app.py                     Streamlit UI and research export
engine.py                  Models, execution, statistics and scanner
requirements.txt           Dependencies
tests/test_engine.py       Synthetic-data validation
.github/workflows/tests.yml  Automated CI
```

Educational research software; no investment advice or live trade execution.
