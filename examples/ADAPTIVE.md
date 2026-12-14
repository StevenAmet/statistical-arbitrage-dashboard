# Example 06 — Adaptive Statistical Arbitrage & Portfolio Optimisation

Generated: 2026-12-14 20:37 UTC

Fixed universe: KO, PEP, JPM, BAC, WFC, C, GS, MS, XOM, CVX, COP, SLB, V, MA, HD, LOW, MCD, SBUX, PG, WMT, SPY, QQQ, IWM, EWA, EWC, EWU, EWG, EWQ, XLF, XLE.

Daily Yahoo adjusted close data, 2015–2024, first trading quarter 2021 Q1. All 435 pair correlations screened each quarter. Up to 24 formation cointegration tests; up to 8 pairs × 6 models × 2 parameter settings validated. Rolling two-year formation and two-year validation. Rank qualifying candidates by validation Sharpe; up to five non-overlapping 20% capital sleeves. Positive validation return in both halves, Sharpe ≥ 0.5, drawdown ≥ −20%, five trades, and positive double-cost return. Remaining sleeves held in cash. Fees 5 bps per leg notional, annual short borrow 2%, gross target 1×. Quarter-end liquidation, next-close execution.

## Actual calculated results

Observed common sessions: 2516; starting capital 100,000 USD; ending capital 93,099.96.

| Metric | Result |
|---|---:|
| Total return | -6.90% |
| Annualised return | -1.78% |
| Annualised volatility | 1.59% |
| Sharpe (zero RF) | -1.12 |
| Max drawdown | -8.12% |
| Trades | 72 |
| Trading costs | 1,448.66 |
| Borrow costs | 713.62 |
| Profitable quarters | 18.75% |
| Cash-only quarters | 0 |
| Average gross exposure | 19.31% |
| Final equity | 93099.96 |

Equal-weight frictionless reference return: 73.00%.
Net return: -6.90%. The adaptive rule did not produce a historical net profit; no parameters were changed to force a positive outcome.
Positive quarters: 18.75%; cash-only quarters: 0. Drawdown: -8.12%.

## Quarterly allocation results

| Quarter | Pairs screened | Configurations passing | Selected pairs | Cash allocation | Net return | End equity |
|---|---:|---:|---:|---:|---:|---:|
| 2021Q1 | 435 | 1 | 1 | 80% | -0.33% | 99,666.83 |
| 2021Q2 | 435 | 5 | 3 | 40% | -0.05% | 99,612.13 |
| 2021Q3 | 435 | 9 | 3 | 40% | 0.03% | 99,641.72 |
| 2021Q4 | 435 | 6 | 2 | 60% | -3.09% | 96,565.20 |
| 2022Q1 | 435 | 9 | 1 | 80% | -0.31% | 96,263.12 |
| 2022Q2 | 435 | 7 | 2 | 60% | -0.66% | 95,632.30 |
| 2022Q3 | 435 | 9 | 4 | 20% | -0.13% | 95,504.11 |
| 2022Q4 | 435 | 7 | 2 | 60% | -1.83% | 93,753.10 |
| 2023Q1 | 435 | 6 | 1 | 80% | -0.49% | 93,291.86 |
| 2023Q2 | 435 | 8 | 3 | 40% | -0.03% | 93,264.50 |
| 2023Q3 | 435 | 5 | 2 | 60% | -0.77% | 92,550.62 |
| 2023Q4 | 435 | 18 | 3 | 40% | -0.13% | 92,430.47 |
| 2024Q1 | 435 | 7 | 2 | 60% | -0.24% | 92,210.02 |
| 2024Q2 | 435 | 21 | 4 | 20% | 0.41% | 92,591.97 |
| 2024Q3 | 435 | 17 | 3 | 40% | -0.26% | 92,351.18 |
| 2024Q4 | 435 | 8 | 4 | 20% | 0.81% | 93,099.96 |

## Selected models and pairs

| Quarter | Pair | Model | Window | Entry | Validation Sharpe | Double-cost validation return | Subsequent return |
|---|---|---|---:|---:|---:|---:|---:|
| 2021Q1 | SPY/XLF | OU spread | 40 | 1.5 | 0.56 | 2.10% | -1.67% |
| 2021Q2 | MA/QQQ | Bollinger ratio | 80 | 2 | 0.93 | 15.59% | -0.42% |
| 2021Q2 | BAC/XLF | Kalman Filter | 80 | 2 | 0.92 | 5.87% | 0.00% |
| 2021Q2 | EWU/EWQ | Bollinger ratio | 80 | 2 | 0.63 | 1.64% | 0.15% |
| 2021Q3 | EWU/EWQ | Bollinger ratio | 80 | 2 | 1.23 | 5.41% | 0.88% |
| 2021Q3 | JPM/BAC | Fixed OLS | 80 | 2 | 1.07 | 7.59% | 2.33% |
| 2021Q3 | MA/QQQ | Bollinger ratio | 80 | 2 | 1.07 | 18.50% | -3.07% |
| 2021Q4 | V/QQQ | Distance pairs (Gatev) | 40 | 1.5 | 0.82 | 11.57% | -8.70% |
| 2021Q4 | BAC/C | Bollinger ratio | 80 | 2 | 0.65 | 7.08% | -6.74% |
| 2022Q1 | BAC/XLF | Fixed OLS | 80 | 2 | 1.25 | 8.87% | -1.56% |
| 2022Q2 | GS/XLF | Distance pairs (Gatev) | 40 | 1.5 | 0.94 | 11.08% | 0.00% |
| 2022Q2 | BAC/MS | OU spread | 40 | 1.5 | 0.70 | 6.91% | -3.28% |
| 2022Q3 | SLB/XLE | Bollinger ratio | 80 | 2 | 1.69 | 24.92% | -0.44% |
| 2022Q3 | BAC/XLF | Distance pairs (Gatev) | 80 | 2 | 0.89 | 6.45% | 0.00% |
| 2022Q3 | GS/MS | Kalman Filter | 80 | 2 | 0.58 | 3.02% | -0.23% |
| 2022Q3 | V/MA | Rolling OLS | 80 | 2 | 0.57 | 3.24% | 0.00% |
| 2022Q4 | SLB/XLE | Bollinger ratio | 80 | 2 | 1.19 | 16.53% | -9.17% |
| 2022Q4 | JPM/BAC | Distance pairs (Gatev) | 80 | 2 | 0.56 | 2.52% | 0.00% |
| 2023Q1 | XOM/XLE | Distance pairs (Gatev) | 80 | 2 | 1.07 | 6.75% | -2.46% |
| 2023Q2 | CVX/XLE | Distance pairs (Gatev) | 80 | 2 | 1.24 | 8.25% | 0.00% |
| 2023Q2 | JPM/XLF | Distance pairs (Gatev) | 80 | 2 | 1.11 | 6.93% | 0.00% |
| 2023Q2 | V/MA | Rolling OLS | 80 | 2 | 0.72 | 3.99% | -0.15% |
| 2023Q3 | CVX/XLE | Bollinger ratio | 80 | 2 | 1.01 | 5.50% | -3.21% |
| 2023Q3 | V/MA | Rolling OLS | 80 | 2 | 0.74 | 4.18% | -0.62% |
| 2023Q4 | GS/MS | Kalman Filter | 40 | 1.5 | 1.05 | 11.53% | -4.00% |
| 2023Q4 | BAC/WFC | Bollinger ratio | 40 | 1.5 | 0.97 | 9.54% | 4.22% |
| 2023Q4 | COP/XLE | OU spread | 80 | 2 | 0.74 | 3.42% | -0.88% |
| 2024Q1 | EWA/EWU | Distance pairs (Gatev) | 80 | 2 | 1.72 | 13.30% | -0.10% |
| 2024Q1 | GS/XLF | OU spread | 40 | 1.5 | 1.39 | 9.02% | -1.09% |
| 2024Q2 | BAC/WFC | Bollinger ratio | 40 | 1.5 | 1.44 | 15.68% | 0.03% |
| 2024Q2 | MS/XLF | Bollinger ratio | 40 | 1.5 | 1.28 | 13.40% | -0.78% |
| 2024Q2 | V/MA | Fixed OLS | 80 | 2 | 0.69 | 2.69% | 2.82% |
| 2024Q2 | XOM/COP | Kalman Filter | 40 | 1.5 | 0.64 | 5.60% | 0.00% |
| 2024Q3 | V/MA | Kalman Filter | 80 | 2 | 1.12 | 3.50% | 0.42% |
| 2024Q3 | GS/XLF | OU spread | 40 | 1.5 | 1.04 | 5.33% | -1.27% |
| 2024Q3 | XOM/XLE | Kalman Filter | 40 | 1.5 | 0.57 | 0.90% | -0.45% |
| 2024Q4 | V/MA | Distance pairs (Gatev) | 80 | 2 | 1.38 | 7.79% | 2.51% |
| 2024Q4 | BAC/XLF | Bollinger ratio | 80 | 2 | 0.97 | 7.70% | 1.15% |
| 2024Q4 | GS/MS | Distance pairs (Gatev) | 80 | 2 | 0.80 | 7.88% | 0.00% |
| 2024Q4 | XOM/CVX | Bollinger ratio | 40 | 1.5 | 0.80 | 4.87% | 0.39% |

## Limitations

The contemporary universe has survivorship and selection bias; adjusted prices are revised by the provider. Common-date intersection can exclude historical dates. Model grid and validation hurdles are research choices, not statistically proven optimal parameters. Prior inspection of 2021–2024 limits claims of independent holdout evidence. No market impact, margin calls, variable borrow availability or cash yield. Not live trading.

Reproduce with python generate_adaptive.py.
