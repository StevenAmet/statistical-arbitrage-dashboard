# Example 06 — Simple systematic research

Generated: 2026-12-14T20:48:30.983088+00:00

Fixed pairs: KO/PEP, V/MA, XOM/CVX, JPM/BAC, EWA/EWC, SPY/QQQ. History 2015–2024, trading 2021–2024. One fixed 60-session log ratio mean-reversion rule (2 entry, 0.25 exit, 4 stop, 40-session maximum). Four preceding calendar quarters validated using exactly the same execution and 252-session warmup. Positive combined net and doubled-cost return, two positive quarters, four closed trades; top three equal sleeves by validation return. Remaining capital in cash. SPY 200-day long/cash trend is a separate directional comparison. Starting USD 100,000, 5 bps fees, 2% annual short borrow.

## Calculated historical results

| Strategy | Total return | Annualised return | Sharpe | Drawdown |
|---|---:|---:|---:|---:|
| Pairs portfolio | 0.41% | 0.10% | 0.06 | -3.06% |
| SPY 200-day trend | 48.78% | 10.48% | 0.92 | -24.21% |
| SPY buy & hold | 68.27% | 13.94% | 0.87 | -24.50% |
| Cash | 0.00% | 0.00% | N/A | 0.00% |

## Cost attribution

- Trading costs: 1,694.53
- Borrow costs: 1,104.84
- Trading P&L before recorded costs: 3,213.95
- Closed pair trades: 47.00
- Trend fees: 1,447.57

## Quarterly pairs portfolio

| Quarter | Selected pairs | Cash budget | Net return | End equity |
|---|---:|---:|---:|---:|
| 2021Q1 | 2 | 33% | 0.14% | 100,142.81 |
| 2021Q2 | 3 | 0% | 0.28% | 100,418.88 |
| 2021Q3 | 2 | 33% | 0.10% | 100,520.99 |
| 2021Q4 | 2 | 33% | 0.51% | 101,031.31 |
| 2022Q1 | 2 | 33% | -1.13% | 99,889.89 |
| 2022Q2 | 0 | 100% | 0.00% | 99,889.89 |
| 2022Q3 | 0 | 100% | 0.00% | 99,889.89 |
| 2022Q4 | 1 | 67% | 0.35% | 100,242.73 |
| 2023Q1 | 2 | 33% | -1.40% | 98,835.47 |
| 2023Q2 | 1 | 67% | -0.29% | 98,552.15 |
| 2023Q3 | 1 | 67% | 0.14% | 98,687.58 |
| 2023Q4 | 2 | 33% | 0.48% | 99,163.48 |
| 2024Q1 | 2 | 33% | 0.67% | 99,827.48 |
| 2024Q2 | 3 | 0% | 0.52% | 100,348.87 |
| 2024Q3 | 3 | 0% | 0.50% | 100,848.94 |
| 2024Q4 | 2 | 33% | -0.43% | 100,414.58 |

## Interpretation

Compare net results with zero-yield cash and the directional references; these are not risk-matched. The pairs portfolio may lose money even when validation is profitable. Positive Sharpe indicates positive arithmetic return per unit of annualised volatility; negative Sharpe indicates negative average return. Drawdown measures peak-to-trough loss. No rules were retuned to force a positive result.

## Limitations

Contemporary fixed pair selection, revised adjusted prices, prior inspection of 2021–2024, no market impact or margin modelling. No proof of a tradeable edge. Reproduce with python generate_simple.py.
