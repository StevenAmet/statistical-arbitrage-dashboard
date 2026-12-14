"""Run fixed adaptive example with real Yahoo market data; publish Markdown."""
from pathlib import Path
from datetime import datetime,timezone
import numpy as np
from sa_adaptive_27.engine import UNIVERSE,START,END,TEST_START,AdaptiveConfig,portfolio_backtest
from sa_adaptive_27.data import fetch_prices
from sa_release_26.research_ui import display

def build():
    out=Path('examples/ADAPTIVE.md')
    lines=['# Example 06 — Adaptive Statistical Arbitrage & Portfolio Optimisation','',
           'Generated: '+datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC'),'',
           'Fixed universe: '+', '.join(UNIVERSE)+'.','',
           'Daily Yahoo adjusted close data, 2015–2024, first trading quarter 2021 Q1. All 435 pair correlations screened each quarter. Up to 24 formation cointegration tests; up to 8 pairs × 6 models × 2 parameter settings validated. Rolling two-year formation and two-year validation. Rank qualifying candidates by validation Sharpe; up to five non-overlapping 20% capital sleeves. Positive validation return in both halves, Sharpe ≥ 0.5, drawdown ≥ −20%, five trades, and positive double-cost return. Remaining sleeves held in cash. Fees 5 bps per leg notional, annual short borrow 2%, gross target 1×. Quarter-end liquidation, next-close execution.','']
    try:
        p,unit=fetch_prices(UNIVERSE,START,END)
        l,q,s,m,refs=portfolio_backtest(p,AdaptiveConfig(),TEST_START,lambda x,msg:print(msg,flush=True))
        lines+=['## Actual calculated results','',f'Observed common sessions: {len(p)}; starting capital 100,000 {unit}; ending capital {m["Final equity"]:,.2f}.','',
                '| Metric | Result |','|---|---:|']
        for k,v in m.items():
            value=f'{v:.2%}' if k in ('Profitable quarters','Average gross exposure') else str(int(v)) if k=='Cash-only quarters' else display(k,v)
            lines.append(f'| {k} | {value} |')
        lines+=['',f'Equal-weight frictionless reference return: {refs["Equal-weight buy & hold"].iloc[-1]/100000-1:.2%}.',
                f'Net return: {m["Total return"]:.2%}. '+('The adaptive rule made a historical net profit, which does not establish future profitability.' if m['Total return']>0 else 'The adaptive rule did not produce a historical net profit; no parameters were changed to force a positive outcome.'),
                f'Positive quarters: {m["Profitable quarters"]:.2%}; cash-only quarters: {m["Cash-only quarters"]}. Drawdown: {m["Max drawdown"]:.2%}.',
                '', '## Quarterly allocation results','',
                '| Quarter | Pairs screened | Configurations passing | Selected pairs | Cash allocation | Net return | End equity |','|---|---:|---:|---:|---:|---:|---:|']
        for _,r in q.iterrows(): lines.append(f'| {r.Quarter} | {r["Pairs screened"]} | {r["Passing configurations"]} | {r["Selected pairs"]} | {r["Unallocated cash weight"]:.0%} | {r["Net return"]:.2%} | {r["End equity"]:,.2f} |')
        lines+=['','## Selected models and pairs','','| Quarter | Pair | Model | Window | Entry | Validation Sharpe | Double-cost validation return | Subsequent return |','|---|---|---|---:|---:|---:|---:|---:|']
        for _,r in s.iterrows(): lines.append(f'| {r.Quarter} | {r.X}/{r.Y} | {r.Model} | {r.Window} | {r.Entry:g} | {r["Validation Sharpe"]:.2f} | {r["Double-cost return"]:.2%} | {r["Realised return"]:.2%} |')
    except Exception as exc:
        lines+=['## Result unavailable','',str(exc),'No simulated substitute or fabricated results.']
    lines+=['','## Limitations','',
            'The contemporary universe has survivorship and selection bias; adjusted prices are revised by the provider. Common-date intersection can exclude historical dates. Model grid and validation hurdles are research choices, not statistically proven optimal parameters. Prior inspection of 2021–2024 limits claims of independent holdout evidence. No market impact, margin calls, variable borrow availability or cash yield. Not live trading.','',
            'Reproduce with python generate_adaptive.py.']
    out.parent.mkdir(exist_ok=True); out.write_text('\n'.join(lines)+'\n',encoding='utf-8')

if __name__=='__main__': build()
