# Example 06 — Adaptive Statistical Arbitrage & Portfolio Optimisation

The new historical report is pending verified execution. Run `python generate_adaptive.py` or see the GitHub Actions workflow. No numerical results have been inserted until actual data is processed.

The fixed preset uses 30 equities and ETFs, 435 possible pairs, 2015–2024 history and quarterly trading from 2021. All six models and two parameter settings are tested on a bounded shortlist using trailing formation and validation periods. Up to five non-overlapping sleeves receive equal fixed capital budgets; unused sleeves remain in cash. All fees and borrow costs are accounted for. A positive historical result is not guaranteed. See the [README](../README.md) for the complete selection rule and limitations.
