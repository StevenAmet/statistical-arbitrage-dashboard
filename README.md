# Statistical Arbitrage & Algorithmic Trading Dashboard

**Author: Steven Amet**

An independent Python/Streamlit research project inspired by Ernest P. Chan's *Algorithmic Trading: Winning Strategies and Their Rationale* (Wiley, 2013). It uses log-price models and a separate execution engine; it does not reproduce Chan's MATLAB example or claim his historical returns.

**Live dashboard:** https://statistical-arbitrage-dashboard-sa.streamlit.app/

## Compact report layout

The shared report stylesheet uses 13px body text, 26px titles, 20px section headings, 16px subheadings, 24px metric values and compact spacing. The institutional dark theme remains the default. Browser Print / Save as PDF uses a light A4 print stylesheet for the current visible content; interactive data grids, charts, collapsed sections and inactive tabs are subject to browser rendering limits. This is a visual-only update; financial models and assumptions are unchanged.

## Version 2.8 — simpler systematic research

[Example 06: simple strategy results](examples/SIMPLE.md). Six economically related fixed pairs (KO/PEP, V/MA, XOM/CVX, JPM/BAC, EWA/EWC, SPY/QQQ), one 60-session log-ratio mean-reversion rule and no parameter optimisation. Reuse exactly the same quarterly execution during validation and testing; allocate up to three equal capital sleeves only to pairs with positive combined validation and double-cost returns, two profitable quarters and four closed trades. Unused capital stays in cash. A separate SPY 200-day moving-average long/cash strategy and passive SPY reference show the difference between directional and market-relative trading. The old adaptive optimiser is preserved in the Advanced section with its negative results. No attempt is made to tune results to a positive target. The dates have been inspected before and are not pristine out-of-sample evidence.

## Version 2.7 — Adaptive Statistical Arbitrage & Portfolio Optimisation

**[Example 06: adaptive portfolio results and financial interpretation](examples/ADAPTIVE.md)**

The original single-pair discovery remains available. The new engine uses a fixed 30-stock/ETF preset (435 combinations), custom universe up to 50, rolling quarterly selection, all six models with a two-configuration grid, and up to five non-overlapping equal-sized capital sleeves. Each quarter screens all return correlations, tests up to 24 pairs for cointegration, and validates up to eight pairs on a separate trailing two-year period after a two-year formation period. Hurdles: positive return in both validation halves, Sharpe ≥ 0.5, ≥5 trades, drawdown no worse than −20%, and positive return under doubled costs. The highest validation Sharpe configurations are allocated, without shared tickers; unused capital stays in cash. No final-quarter returns enter selection. Positions are closed at each quarter end, with transaction and borrow costs included. The dedicated report workflow produces actual net results, quarterly attribution and selected models. No promised positive returns; the fixed contemporary universe has survivorship bias, and previously inspected dates are not a pristine holdout. The bounded shortlist and parameter grid are deliberate free-hosting computational trade-offs.

## Version 2.6 — deployment reliability

All runtime modules now live in an isolated release package (`sa_release_26`), with relative imports inside that package. This avoids stale top-level module collisions during Streamlit hot reloads. The app resets transient research objects on a release change and displays a diagnostic if a required import fails. Older modules remain for compatibility with existing scripts. No trading rules or example parameters were intentionally changed.

If Community Cloud continues to serve an older build, use Manage app → Reboot app. The current header should display V2.6.

## Version 2.5 — reproducibility audit and profitability-aware discovery

- Chan original-method panel now reports numerical gaps versus the printed MATLAB reference (26.2252% APR and 2.361162 Sharpe), the exact data window, data fingerprint, and an adjusted/unadjusted Yahoo price comparison. Original companion file is needed to verify exact results; no fitting to published numbers.
- Example 04 is the executable modern KO/PEP distance-method adaptation. The inaccessible 1960s Figure 1 panel is retired.
- Example 05 uses a three-way chronological split: for the default 60% development fraction, 40% formation / 20% validation / 40% final test. Scan 190 pairs, shortlist up to 40 by formation p-value with positive hedge beta, validate profitability and costs, lock one candidate by validation Sharpe. Hurdles: positive net return, Sharpe ≥ 0.5, drawdown no worse than −20%, ≥5 trades and positive double-cost return. Raw and BY-adjusted p-values remain visible, not waived or interpreted as proof. If nobody qualifies the rule remains in cash. No final-period performance is used for ranking. Historical universe selection and prior research inspection limit claims of truly unseen performance.
- [Updated results](examples/RESULTS.md) report both positive and negative final outcomes.

## Version 2.4 — historical changelog (superseded by V2.5)

The main example buttons 03 and 04 now open publication-specific research panels. The former modern adaptations remain available separately and in the historical report.

- **Chan (2013), Example 3.3:** EWA/EWC, 26 April 2006–9 April 2012; independent price-level Kalman implementation, delta 0.0001, measurement variance 0.001, initial state/covariance zero, published one-standard-deviation entry AND exit rules, updated share hedge ratio, previous-close positions and gross invested notional returns. No added cost, stop or holdout assumptions. Published APR 26.2%, Sharpe 2.4. Yahoo prices are a comparison only; upload the author's legitimately obtained companion MAT file (tday, syms, cl) or original-price CSV to match the data vintage. [Wiley companion](https://www.wiley.com/go/algotrading).
- **Gatev et al. (2006), Figure 1:** Kennecott/Uniroyal, pair 5. Figure caption August 1963–January 1964; main text says August 1962. Both interpretations are available and caption dates are the default. Twelve-month formation, six-month trading, two historical SD divergence, price crossing exit, one dollar per leg at entry, end liquidation. Original CRSP history is required for a numerical replication; the app accepts a licensed CSV (Date,Kennecott,Uniroyal). No modern proxy is substituted. [Original figure](https://depot.som.yale.edu/icf/papers/fileuploads/2573/original/08-03.pdf#page=44).
- Versioned application imports avoid stale Streamlit module names. Original and modern backtest returns use different capital conventions and should not be directly compared.

## Version 2.3 — pair discovery and historical sensitivity

- Example 05 scans 20 USD equities (190 candidate pairs) over 2015–2024 and automatically evaluates the highest-ranked training candidate. Raw and Benjamini–Yekutieli-adjusted p-values are displayed; if no candidate passes the adjusted 5% threshold the result is explicitly exploratory.
- Model-specific statistical relationship assessment explains the relevance of static cointegration to each trading rule.
- The History sensitivity tab compares original, three-, five- and ten-year training histories with identical holdout dates, costs and parameters. Incomplete history is identified; the analysis does not select the best return.
- The [historical research report](examples/RESULTS.md) includes the discovery result and the fixed-holdout training-history comparison when Yahoo data is available. The original four preset dates remain unchanged to preserve comparability.

## Version 2.2 — one-click research examples

Select an example on the dashboard to automatically populate all sidebar filters and execute its backtest. The fixed windows make the results reproducible.

| Example | Assets | Strategy | Dates |
|---|---|---|---|
| 01 | META / AAPL | Rolling OLS | 2020–2024 |
| 02 | SPY / QQQ | Bollinger ratio | 2020–2024 |
| 03 | EWA / EWC | Chan-inspired Kalman Filter | 26 Apr 2006–9 Apr 2012 |
| 04 | KO / PEP | Gatev-inspired distance pairs | 2020–2024 |

**[View the four historical example results and detailed financial interpretations](examples/RESULTS.md).** Results are calculated with the same engine and fixed configuration used by the app. A dedicated GitHub Actions workflow generates the report and publishes it to this repository; if a data request fails, it reports the failure explicitly. Run `python generate_examples.py` locally to reproduce the report.

The Chan preset uses the original ETF pair and historical period, but our thresholds, holdout, log-price model and execution differ from the original book. KO/PEP is a modern illustration of Gatev's methodology, not a claim of a specific pair from the paper.

## Version 2.1 — security search and scanner reliability

- Search by ticker or company name using a built-in catalogue of commonly traded equities, ETFs and other instruments. The optional Yahoo lookup adds global listings on demand; exact ticker entry is also supported.
- Two-security scans automatically backtest the only candidate. Visible data and backtest status, actionable provider errors, and explicit zero-trade results replace ambiguous empty screens.
- Automated UI tests use an absolute entrypoint path and mocked market data to cover Yahoo Finance scanner selection without relying on external access.

## Features

- Dynamic two-ticker research using Yahoo Finance adjusted daily closes, a common-currency CSV, or explicitly synthetic demo prices.
- Six models: Kalman Filter, Rolling OLS, Fixed OLS, Bollinger ratio, Ornstein–Uhlenbeck spread (discrete AR(1) implementation), and Gatev-inspired distance pairs.
- Institutional dark theme, interactive metric help and contextual interpretation, same-window reference portfolios, cost stress tests and three expanding-window walk-forward folds.
- Training-only Engle–Granger cointegration, return correlation, descriptive residual ADF and half-life diagnostics.
- Pair scanner (up to 20 tickers), with conservative Benjamini–Yekutieli multiple-testing adjustment.
- Chronological training/holdout split; causal estimation and next-common-close execution; daily notional rebalancing, transaction fees and short borrowing costs.
- Returns, drawdown, Sharpe, Sortino, trade ledger, dynamic hedge beta and comparison charts.
- Deterministic research reporting (no LLM/API key), Excel export and automated engine tests.

## Research origins

- Ernest P. Chan (2013), [Algorithmic Trading: Winning Strategies and Their Rationale](https://www.wiley.com/en-ie/algorithmic-trading-winning-strategies-and-their-rationale-p-9781118460146), Wiley.
- Gatev, E., Goetzmann, W. N., & Rouwenhorst, K. G. (2006), [Pairs Trading: Performance of a Relative-Value Arbitrage Rule](https://doi.org/10.1093/rfs/hhj020), Review of Financial Studies, 19(3), 797–827. The distance model normalises prices to their first formation close, freezes the formation gap standard deviation, and trades equal-dollar legs using configurable divergence/convergence rules. It is an adaptation, not a replication of the paper's portfolio returns.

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

The hedge model uses log prices, so beta is an approximate relative dollar hedge, not a share ratio. Kalman innovations are standardised by prediction variance. Rolling/OU models use prior observations; fixed OLS fits training data only. The holdout begins flat and signals execute at the following common close, with final liquidation. Positions are rebalanced daily. Costs include fees on each leg's turnover and constant daily short borrow; cash earns no interest. No margin calls, borrow availability constraints, market impact, FX conversion, or live execution. Common dates are used without filling missing prices; different exchange closing times can cause timing mismatch. Same quote currency only; GBp and GBP are treated as different units unless converted before CSV upload. Annualisation assumes 252 common sessions per year. The scanner ranks training results only; repeated holdout inspection creates selection bias. An additional expanding-window walk-forward check uses three disjoint evaluation folds with fixed parameters and compulsory fold-end liquidation. It is not nested optimisation. Synthetic data is not market evidence.

## Project structure

```text
app.py                     Streamlit UI and research export
engine.py                  Models, execution, statistics and scanner
requirements.txt           Dependencies
tests/test_engine.py       Synthetic-data validation
.github/workflows/tests.yml  Automated CI
```

Educational research software; no investment advice or live trade execution.
