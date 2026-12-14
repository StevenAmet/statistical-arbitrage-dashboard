"""Generate the actual simple research report from Yahoo prices."""
from pathlib import Path
from datetime import datetime,timezone
from sa_simple_28.engine import PAIRS,SYMBOLS,START,END,TEST_START,Settings,run
from sa_release_26.market_data import fetch_prices
from sa_release_26.research_ui import display
def build():
    out=Path('examples/SIMPLE.md')
    lines=['# Example 06 — Simple systematic research','', 'Generated: '+datetime.now(timezone.utc).isoformat(),'',
           'Fixed pairs: '+', '.join(a+'/'+b for a,b in PAIRS)+'. History 2015–2024, trading 2021–2024. One fixed 60-session log ratio mean-reversion rule (2 entry, 0.25 exit, 4 stop, 40-session maximum). Four preceding calendar quarters validated using exactly the same execution and 252-session warmup. Positive combined net and doubled-cost return, two positive quarters, four closed trades; top three equal sleeves by validation return. Remaining capital in cash. SPY 200-day long/cash trend is a separate directional comparison. Starting USD 100,000, 5 bps fees, 2% annual short borrow.','']
    try:
        p,unit=fetch_prices(SYMBOLS,START,END)
        l,q,r,curves,m,c=run(p,Settings(),TEST_START)
        lines+=['## Calculated historical results','','| Strategy | Total return | Annualised return | Sharpe | Drawdown |','|---|---:|---:|---:|---:|']
        for _,x in m.iterrows(): lines.append('| '+' | '.join([x.Strategy]+[display(k,x[k]) for k in ['Total return','Annualised return','Sharpe (zero RF)','Max drawdown']])+' |')
        lines+=['','## Cost attribution','']+[f'- {k}: {v:,.2f}' for k,v in c.items()]
        lines+=['','## Quarterly pairs portfolio','','| Quarter | Selected pairs | Cash budget | Net return | End equity |','|---|---:|---:|---:|---:|']
        for _,x in q.iterrows(): lines.append(f'| {x.Quarter} | {x["Selected pairs"]} | {x["Cash budget"]:.0%} | {x["Net return"]:.2%} | {x["End equity"]:,.2f} |')
        lines+=['','## Interpretation','', 'Compare net results with zero-yield cash and the directional references; these are not risk-matched. The pairs portfolio may lose money even when validation is profitable. Positive Sharpe indicates positive arithmetic return per unit of annualised volatility; negative Sharpe indicates negative average return. Drawdown measures peak-to-trough loss. No rules were retuned to force a positive result.']
    except Exception as exc: lines+=['## Results unavailable','',str(exc),'No simulated substitute.']
    lines+=['','## Limitations','','Contemporary fixed pair selection, revised adjusted prices, prior inspection of 2021–2024, no market impact or margin modelling. No proof of a tradeable edge. Reproduce with python generate_simple.py.']
    out.parent.mkdir(exist_ok=True); out.write_text('\n'.join(lines)+'\n',encoding='utf-8')
if __name__=='__main__': build()
