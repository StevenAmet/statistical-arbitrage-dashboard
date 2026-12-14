# Five worked examples — historical backtests

Generated: 2026-12-14 20:14 UTC. Source: Yahoo Finance adjusted daily closes; exact presets from the application.
No synthetic data is substituted. Figures are net of modelled transaction and borrowing costs, not recommendations or forecasts. Historical data can be revised by its provider.

All examples use 100,000 starting capital in USD, 60% chronological training, 40% holdout, 1× gross exposure, 5 bps per leg notional, 2% annual short borrow, next-common-close execution and compulsory final liquidation. Entry/exit thresholds are given per example.

## Comparison

| Example | Model | Net return | Annualised return | Sharpe (0 RF) | Max drawdown | Trades |
|---|---|---:|---:|---:|---:|---:|
| 01 — META / AAPL | Rolling OLS | 1.51% | 0.75% | 0.13 | -12.63% | 9 |
| 02 — SPY / QQQ | Bollinger ratio | -4.18% | -2.11% | -0.76 | -6.00% | 11 |
| 03 — Chan: EWA / EWC | Kalman Filter | 0.77% | 0.32% | 0.08 | -9.58% | 32 |
| 04 — Gatev: KO / PEP | Distance pairs (Gatev) | -2.21% | -1.11% | -0.26 | -6.45% | 9 |
| 05 — SLB / LOW | Rolling OLS | -1.37% | -0.34% | 0.02 | -17.96% | 16 |

## 01 | META / AAPL

Two large US technology companies with shared sector exposure but different business drivers. A useful test of whether correlation is enough to produce a stable spread.

**Configuration:** 2020-01-01 to 2025-01-01 (exclusive); Rolling OLS; entry 2σ, exit 0.25σ, stop 4σ; 60-session lookback; maximum hold 40 sessions.

**Observed data:** 2020-01-02 through 2024-12-31; 1,258 common sessions; holdout begins 2022-12-29.

| Performance metric | Strategy |
|---|---:|
| Calmar ratio | 0.06 |
| Profit factor | 1.12 |
| Average trade P&L | 168.07 |
| Time invested | 27.58% |
| Annualised turnover | 1117.07% |
| Total return | 1.51% |
| Annualised return | 0.75% |
| Annualised volatility | 7.93% |
| Sharpe (zero RF) | 0.13 |
| Sortino (zero target) | 0.20 |
| Max drawdown | -12.63% |
| Trades | 9 |
| Win rate | 55.56% |
| Trading costs | 1,205.13 |
| Borrow costs | 525.05 |

| Training diagnostic | Value |
|---|---:|
| Normalised price distance (MSE) | 0.59129 |
| Correlation (daily returns) | 0.63 |
| Engle-Granger p-value | 0.63469 |
| Residual ADF p-value (descriptive) | 0.37459 |
| Half-life (sessions) | 129.03 |
| Log-price hedge beta | 0.11 |

### Interpretation

- **Profitability:** Net return of 1.51% changes USD 100,000 to USD 101,512.66. The frictionless 50/50 buy-and-hold reference returned 241.99%; strategy minus reference is -240.47 percentage points. The exposures are not risk-matched.
- **Risk-adjusted return:** Sharpe 0.13 is modest by rough research conventions. Reference Sharpe: 2.32. A Sharpe of 2 means two units of annualised arithmetic excess return per unit of annualised volatility; zero risk-free rate is assumed.
- **Downside risk:** Maximum drawdown -12.63% implies 14.45% recovery to regain the previous equity peak.
- **Statistical relationship:** Training Engle–Granger p-value 0.63469 does not reject the no-cointegration null at 5%. Correlation 0.63 is not evidence of cointegration. Estimated half-life: 129.03 sessions (N/A if not estimable).
- **Trade evidence:** 9 closed trades; net win rate 55.56%; transaction fees USD 1,205.13; borrow costs USD 525.05. Fewer than 30 trades: interpret estimates cautiously.

### Cost sensitivity

| Cost multiple | Net return | Sharpe |
|---:|---:|---:|
| 0× | 3.16% | 0.24 |
| 1× | 1.51% | 0.13 |
| 2× | -0.11% | 0.03 |
| 3× | -1.70% | -0.07 |

### Walk-forward validation

| Fold | Test start | Test end | Net return | Sharpe |
|---:|---|---|---:|---:|
| 1 | 2022-12-29 | 2023-08-30 | 10.99% | 3.13 |
| 2 | 2023-08-31 | 2024-05-01 | 1.52% | 0.35 |
| 3 | 2024-05-02 | 2024-12-31 | -9.94% | -1.45 |

Combined walk-forward return: 1.48%. Each evaluation block is non-overlapping, starts flat and closes at its end; parameters are fixed, not optimised.

### Training-history sensitivity (same holdout)

| Training window | Actual start | Training sessions | p-value | Net return | Sharpe | Status |
|---|---|---:|---:|---:|---:|---|
| Original formation | 2020-01-02 | 754 | 0.63469 | 1.51% | 0.13 | Full requested history |
| 3-year formation | 2019-12-30 | 756 | 0.66772 | 1.51% | 0.13 | Full requested history |
| 5-year formation | 2017-12-29 | 1258 | 0.97862 | 1.51% | 0.13 | Full requested history |
| 10-year formation | 2012-12-31 | 2517 | 0.98545 | 1.51% | 0.13 | Full requested history |

All rows share the original holdout dates and parameters. Longer training can increase power or introduce obsolete regimes; this table is exploratory, not an optimisation.

## 02 | SPY / QQQ

Two overlapping US equity ETFs. QQQ is more technology-oriented than SPY; persistent sector trends can prevent ratio convergence.

**Configuration:** 2020-01-01 to 2025-01-01 (exclusive); Bollinger ratio; entry 2σ, exit 0.25σ, stop 4σ; 60-session lookback; maximum hold 40 sessions.

**Observed data:** 2020-01-02 through 2024-12-31; 1,258 common sessions; holdout begins 2022-12-29.

| Performance metric | Strategy |
|---|---:|
| Calmar ratio | -0.35 |
| Profit factor | 0.44 |
| Average trade P&L | -380.42 |
| Time invested | 51.19% |
| Annualised turnover | 1196.88% |
| Total return | -4.18% |
| Annualised return | -2.11% |
| Annualised volatility | 2.75% |
| Sharpe (zero RF) | -0.76 |
| Sortino (zero target) | -1.03 |
| Max drawdown | -6.00% |
| Trades | 11 |
| Win rate | 54.55% |
| Trading costs | 1,163.99 |
| Borrow costs | 997.45 |

| Training diagnostic | Value |
|---|---:|
| Normalised price distance (MSE) | 0.05207 |
| Correlation (daily returns) | 0.93 |
| Engle-Granger p-value | 0.80840 |
| Residual ADF p-value (descriptive) | 0.59825 |
| Half-life (sessions) | 122.54 |
| Log-price hedge beta | 1.11 |

### Interpretation

- **Profitability:** Net return of -4.18% changes USD 100,000 to USD 95,815.41. The frictionless 50/50 buy-and-hold reference returned 75.75%; strategy minus reference is -79.94 percentage points. The exposures are not risk-matched.
- **Risk-adjusted return:** Sharpe -0.76 is negative by rough research conventions. Reference Sharpe: 1.92. A Sharpe of 2 means two units of annualised arithmetic excess return per unit of annualised volatility; zero risk-free rate is assumed.
- **Downside risk:** Maximum drawdown -6.00% implies 6.38% recovery to regain the previous equity peak.
- **Statistical relationship:** Training Engle–Granger p-value 0.80840 does not reject the no-cointegration null at 5%. Correlation 0.93 is not evidence of cointegration. Estimated half-life: 122.54 sessions (N/A if not estimable).
- **Trade evidence:** 11 closed trades; net win rate 54.55%; transaction fees USD 1,163.99; borrow costs USD 997.45. Fewer than 30 trades: interpret estimates cautiously.

### Cost sensitivity

| Cost multiple | Net return | Sharpe |
|---:|---:|---:|
| 0× | -2.03% | -0.36 |
| 1× | -4.18% | -0.76 |
| 2× | -6.29% | -1.16 |
| 3× | -8.35% | -1.55 |

### Walk-forward validation

| Fold | Test start | Test end | Net return | Sharpe |
|---:|---|---|---:|---:|
| 1 | 2022-12-29 | 2023-08-30 | -4.44% | -2.18 |
| 2 | 2023-08-31 | 2024-05-01 | 1.03% | 0.76 |
| 3 | 2024-05-02 | 2024-12-31 | -1.29% | -0.65 |

Combined walk-forward return: -4.70%. Each evaluation block is non-overlapping, starts flat and closes at its end; parameters are fixed, not optimised.

### Training-history sensitivity (same holdout)

| Training window | Actual start | Training sessions | p-value | Net return | Sharpe | Status |
|---|---|---:|---:|---:|---:|---|
| Original formation | 2020-01-02 | 754 | 0.80840 | -4.18% | -0.76 | Full requested history |
| 3-year formation | 2019-12-30 | 756 | 0.79071 | -4.18% | -0.76 | Full requested history |
| 5-year formation | 2017-12-29 | 1258 | 0.80326 | -4.18% | -0.76 | Full requested history |
| 10-year formation | 2012-12-31 | 2517 | 0.42637 | -4.18% | -0.76 | Full requested history |

All rows share the original holdout dates and parameters. Longer training can increase power or introduce obsolete regimes; this table is exploratory, not an optimisation.

## 03 | Chan: EWA / EWC

The Australia and Canada ETF pair from Chan (2013), Example 3.3, using the original historical interval. This is a separate log-price, cost-inclusive holdout implementation, not a replication of the book’s raw-price MATLAB example.

**Configuration:** 2006-04-26 to 2012-04-10 (exclusive); Kalman Filter; entry 1σ, exit 0σ, stop 4σ; 60-session lookback; maximum hold 40 sessions.

**Observed data:** 2006-04-26 through 2012-04-09; 1,500 common sessions; holdout begins 2009-11-19.

| Performance metric | Strategy |
|---|---:|
| Calmar ratio | 0.03 |
| Profit factor | 1.05 |
| Average trade P&L | 23.96 |
| Time invested | 76.83% |
| Annualised turnover | 2913.08% |
| Total return | 0.77% |
| Annualised return | 0.32% |
| Annualised volatility | 5.83% |
| Sharpe (zero RF) | 0.08 |
| Sortino (zero target) | 0.12 |
| Max drawdown | -9.58% |
| Trades | 32 |
| Win rate | 59.38% |
| Trading costs | 3,443.50 |
| Borrow costs | 1,824.24 |

| Training diagnostic | Value |
|---|---:|
| Normalised price distance (MSE) | 0.00947 |
| Correlation (daily returns) | 0.79 |
| Engle-Granger p-value | 0.22931 |
| Residual ADF p-value (descriptive) | 0.08993 |
| Half-life (sessions) | 20.77 |
| Log-price hedge beta | 0.81 |

### Interpretation

- **Profitability:** Net return of 0.77% changes USD 100,000 to USD 100,766.87. The frictionless 50/50 buy-and-hold reference returned 10.00%; strategy minus reference is -9.23 percentage points. The exposures are not risk-matched.
- **Risk-adjusted return:** Sharpe 0.08 is modest by rough research conventions. Reference Sharpe: 0.28. A Sharpe of 2 means two units of annualised arithmetic excess return per unit of annualised volatility; zero risk-free rate is assumed.
- **Downside risk:** Maximum drawdown -9.58% implies 10.59% recovery to regain the previous equity peak.
- **Statistical relationship:** Training Engle–Granger p-value 0.22931 does not reject the no-cointegration null at 5%. Correlation 0.79 is not evidence of cointegration. Estimated half-life: 20.77 sessions (N/A if not estimable).
- **Trade evidence:** 32 closed trades; net win rate 59.38%; transaction fees USD 3,443.50; borrow costs USD 1,824.24. Trade observations can be dependent; the count does not prove robustness.

### Cost sensitivity

| Cost multiple | Net return | Sharpe |
|---:|---:|---:|
| 0× | 6.25% | 0.47 |
| 1× | 0.77% | 0.08 |
| 2× | -4.44% | -0.30 |
| 3× | -9.38% | -0.67 |

### Walk-forward validation

| Fold | Test start | Test end | Net return | Sharpe |
|---:|---|---|---:|---:|
| 1 | 2009-11-19 | 2010-09-07 | 1.06% | 0.27 |
| 2 | 2010-09-08 | 2011-06-22 | -3.86% | -0.86 |
| 3 | 2011-06-23 | 2012-04-09 | 4.95% | 1.00 |

Combined walk-forward return: 1.98%. Each evaluation block is non-overlapping, starts flat and closes at its end; parameters are fixed, not optimised.

### Training-history sensitivity (same holdout)

| Training window | Actual start | Training sessions | p-value | Net return | Sharpe | Status |
|---|---|---:|---:|---:|---:|---|
| Original formation | 2006-04-26 | 900 | 0.22931 | 0.77% | 0.08 | Full requested history |
| 3-year formation | 2006-11-20 | 755 | 0.38159 | -0.21% | 0.01 | Full requested history |
| 5-year formation | 2004-11-19 | 1259 | 0.32465 | -2.31% | -0.15 | Full requested history |
| 10-year formation | 1999-11-19 | 2515 | 0.51678 | 1.10% | 0.15 | Full requested history |

All rows share the original holdout dates and parameters. Longer training can increase power or introduce obsolete regimes; this table is exploratory, not an optimisation.

## 04 | Gatev: KO / PEP

A modern consumer-staples illustration of Gatev, Goetzmann and Rouwenhorst (2006). KO/PEP is our selected example, not a claim that the original study used this particular pair. The rule uses normalised price divergence, frozen formation volatility and equal-dollar legs.

**Configuration:** 2020-01-01 to 2025-01-01 (exclusive); Distance pairs (Gatev); entry 2σ, exit 0.25σ, stop 4σ; 60-session lookback; maximum hold 40 sessions.

**Observed data:** 2020-01-02 through 2024-12-31; 1,258 common sessions; holdout begins 2022-12-29.

| Performance metric | Strategy |
|---|---:|
| Calmar ratio | -0.17 |
| Profit factor | 0.70 |
| Average trade P&L | -245.72 |
| Time invested | 49.21% |
| Annualised turnover | 988.07% |
| Total return | -2.21% |
| Annualised return | -1.11% |
| Annualised volatility | 3.97% |
| Sharpe (zero RF) | -0.26 |
| Sortino (zero target) | -0.35 |
| Max drawdown | -6.45% |
| Trades | 9 |
| Win rate | 33.33% |
| Trading costs | 955.97 |
| Borrow costs | 957.72 |

| Training diagnostic | Value |
|---|---:|
| Normalised price distance (MSE) | 0.01797 |
| Correlation (daily returns) | 0.77 |
| Engle-Granger p-value | 0.09603 |
| Residual ADF p-value (descriptive) | 0.02862 |
| Half-life (sessions) | 27.10 |
| Log-price hedge beta | 0.94 |

### Interpretation

- **Profitability:** Net return of -2.21% changes USD 100,000 to USD 97,788.49. The frictionless 50/50 buy-and-hold reference returned -3.90%; strategy minus reference is +1.69 percentage points. The exposures are not risk-matched.
- **Risk-adjusted return:** Sharpe -0.26 is negative by rough research conventions. Reference Sharpe: -0.09. A Sharpe of 2 means two units of annualised arithmetic excess return per unit of annualised volatility; zero risk-free rate is assumed.
- **Downside risk:** Maximum drawdown -6.45% implies 6.90% recovery to regain the previous equity peak.
- **Statistical relationship:** Training Engle–Granger p-value 0.09603 does not reject the no-cointegration null at 5%. Correlation 0.77 is not evidence of cointegration. Estimated half-life: 27.10 sessions (N/A if not estimable).
- **Trade evidence:** 9 closed trades; net win rate 33.33%; transaction fees USD 955.97; borrow costs USD 957.72. Fewer than 30 trades: interpret estimates cautiously.

### Cost sensitivity

| Cost multiple | Net return | Sharpe |
|---:|---:|---:|
| 0× | -0.26% | -0.01 |
| 1× | -2.21% | -0.26 |
| 2× | -4.12% | -0.51 |
| 3× | -6.00% | -0.75 |

### Walk-forward validation

| Fold | Test start | Test end | Net return | Sharpe |
|---:|---|---|---:|---:|
| 1 | 2022-12-29 | 2023-08-30 | -3.74% | -1.71 |
| 2 | 2023-08-31 | 2024-05-01 | 0.85% | 0.24 |
| 3 | 2024-05-02 | 2024-12-31 | 4.19% | 1.96 |

Combined walk-forward return: 1.15%. Each evaluation block is non-overlapping, starts flat and closes at its end; parameters are fixed, not optimised.

### Training-history sensitivity (same holdout)

| Training window | Actual start | Training sessions | p-value | Net return | Sharpe | Status |
|---|---|---:|---:|---:|---:|---|
| Original formation | 2020-01-02 | 754 | 0.09603 | -2.21% | -0.26 | Full requested history |
| 3-year formation | 2019-12-30 | 756 | 0.08594 | -2.28% | -0.27 | Full requested history |
| 5-year formation | 2017-12-29 | 1258 | 0.08690 | 2.91% | 0.42 | Full requested history |
| 10-year formation | 2012-12-31 | 2517 | 0.00646 | 2.91% | 0.30 | Full requested history |

All rows share the original holdout dates and parameters. Longer training can increase power or introduce obsolete regimes; this table is exploratory, not an optimisation.

## 05 | Quantitative pair discovery

Scan 20 established USD equities (190 pairs), rank by training-only Engle–Granger p-value with Benjamini–Yekutieli correction, then evaluate the top candidate on the untouched chronological holdout. This fixed contemporary universe has survivorship/selection bias.

**Universe:** KO, PEP, JPM, BAC, WFC, C, GS, MS, XOM, CVX, COP, SLB, V, MA, HD, LOW, MCD, SBUX, PG, WMT. Fixed 2015–2024 dates; 60% formation, 40% holdout; Rolling OLS and standard costs.

190 pairs tested; 12 raw p-values below 0.05; 0 adjusted p-values below 0.05. Top-ranked pair: SLB / LOW. Holdout starts 2020-12-30.
No adjusted-significant candidate: the selected pair is exploratory.

| Rank | Pair | Raw p-value | BY-adjusted p-value |
|---:|---|---:|---:|
| 1 | SLB / LOW | 0.00586 | 1.00000 |
| 2 | SLB / SBUX | 0.00722 | 1.00000 |
| 3 | PEP / SLB | 0.01139 | 1.00000 |
| 4 | V / HD | 0.01198 | 1.00000 |
| 5 | LOW / WMT | 0.01749 | 1.00000 |
| 6 | HD / WMT | 0.01996 | 1.00000 |
| 7 | MA / WMT | 0.02635 | 1.00000 |
| 8 | SLB / PG | 0.03186 | 1.00000 |
| 9 | V / MA | 0.03749 | 1.00000 |
| 10 | SLB / HD | 0.03884 | 1.00000 |

### Top candidate holdout results

| Metric | Value |
|---|---:|
| Calmar ratio | -0.02 |
| Profit factor | 0.95 |
| Average trade P&L | -85.47 |
| Time invested | 23.24% |
| Annualised turnover | 994.50% |
| Total return | -1.37% |
| Annualised return | -0.34% |
| Annualised volatility | 10.05% |
| Sharpe (zero RF) | 0.02 |
| Sortino (zero target) | 0.02 |
| Max drawdown | -17.96% |
| Trades | 16 |
| Win rate | 50.00% |
| Trading costs | 1,978.65 |
| Borrow costs | 1,072.97 |

Net return -1.37%, versus 77.15% for the frictionless 50/50 reference. Strategy Sharpe 0.02 versus reference 0.67. The pair was ranked by training p-values, not holdout returns. Contemporary universe selection creates survivorship/selection bias.

## Original publication studies (separate from modern adaptations)

### Chan (2013), Example 3.3

EWA/EWC, 26 April 2006–9 April 2012; price levels, delta 0.0001, measurement variance 0.001, zero initial state and covariance, entry and exit at the corresponding ±1 forecast-SD boundary, previous-close positions, gross-notional daily return denominator and no transaction/borrow costs. No 60/40 holdout. Published APR 26.2%, Sharpe 2.4 (rounded).

**Calculated original-method comparison using Yahoo adjusted prices:** APR 17.14%; Sharpe 1.86; total return 156.43%; 1500 observed sessions. Not an original-data verification: fixed noise variance is sensitive to data vintage and price scale. The app accepts the author’s companion MAT file for a data-vintage match.

### Gatev et al. (2006), Figure 1

Kennecott and Uniroyal, pair 5. Figure caption: August 1963–January 1964; body text: August 1962 start (source inconsistency). Twelve-month formation, six-month trading, 2 historical gap SD entry, crossing exit, one dollar long and short at entry, final liquidation. Published illustration reports five openings and the first opening/closing on trading days 7/36. No verified original CRSP price series is available to this app, so no numerical replication is claimed. The dashboard accepts a licensed historical CSV; KO/PEP above is only a modern adaptation.

[Figure 1 and paper](https://depot.som.yale.edu/icf/papers/fileuploads/2573/original/08-03.pdf#page=44)

## Research limitations

These are independent adaptations. Chan’s original reported results and Gatev et al.’s published portfolio statistics are not results of this code. The Gatev preset uses a modern selected pair, not the paper’s historical CRSP universe. No margin calls, market impact, FX conversion, borrow availability or live execution are modelled. Repeatedly examining the same holdout is not genuine new out-of-sample evidence. See the project README for methodology.

Reproduce: run **python generate_examples.py** from the repository root after installing requirements.
