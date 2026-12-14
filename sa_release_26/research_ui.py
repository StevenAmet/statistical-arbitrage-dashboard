"""Institutional research UI and metric education."""
import numpy as np
BOOK='https://www.wiley.com/en-ie/algorithmic-trading-winning-strategies-and-their-rationale-p-9781118460146'
PAPER='https://doi.org/10.1093/rfs/hhj020'
HELP={
'Total return':'Net change in starting equity across the evaluation window, after modelled fees and borrow costs. +10% turns 100,000 into 110,000. Compare against cash and matched-period asset references.',
'Annualised return':'Compound annual growth rate (252 sessions). 12% means equity would compound at 12% annually if that historical rate persisted; it is not a forecast.',
'Sharpe (zero RF)':'Annualised arithmetic excess return divided by annualised volatility; risk-free rate assumed zero. 0–1 modest, 1–2 strong, 2–3 very strong, above 3 unusual (heuristics, not universal targets). Compare same period, risk-free convention, costs and leverage. High Sharpe can reflect short samples, smoothing or overfitting.',
'Max drawdown':'Largest peak-to-trough loss in equity, including the initial capital. A −20% drawdown requires +25% recovery. Smaller absolute drawdown is generally preferable at comparable returns.',
'Annualised volatility':'Standard deviation of daily strategy returns × square root of 252. 10% means annualised dispersion, not a maximum loss. Compare with the same-period 50/50 portfolio and asset volatility.',
'Sortino (zero target)':'Annualised mean return divided by downside deviation relative to zero. A ratio of 2 means twice the annualised return per unit of downside risk. Above 1 is often useful, above 2 strong; conventions differ.',
'Trades':'Completed round trips, including forced liquidation at the end. Small samples are statistically fragile; trade count alone says nothing about profitability.',
'Win rate':'Percentage of closed trades with positive net P&L. 60% means six of ten trades were profitable; large losers can still outweigh small wins.',
'Calmar ratio':'Compound annualised return divided by absolute maximum drawdown. 1 means annual growth equals historical drawdown magnitude; 2 means twice as much. Undefined if drawdown is zero.',
'Profit factor':'Gross winning trade P&L divided by absolute gross losing trade P&L, after costs. 1 is break-even, 1.5 means 1.50 won per 1 lost, above 2 is strong in many research contexts. Undefined without losing trades.',
'Average trade P&L':'Mean net currency-unit P&L per completed round trip. Compare with capital and cost per trade; not independent of position size.',
'Time invested':'Fraction of evaluation closes with an executed open spread. Low exposure can make annualised Sharpe unstable and may indicate limited opportunity.',
'Annualised turnover':'Sum of absolute leg notional changes relative to equity, scaled to 252 sessions. 500% means roughly five times equity traded annually; high turnover increases friction.',
'Trading costs':'Total fees on absolute traded notional of both legs, including daily rebalances and final liquidation.',
'Borrow costs':'Estimated short financing cost accrued on short market value each common session; actual availability and rates can change.',
'Correlation (daily returns)':'Pearson correlation of training daily returns (−1 to +1). +0.8 is strong positive co-movement, but does not prove a stationary spread.',
'Engle-Granger p-value':'Training-only test of no cointegration. Below 0.05 is conventional evidence against the null under test assumptions; not a 95% probability of profit. Pair scanning requires multiple-testing correction.',
'Residual ADF p-value (descriptive)':'Ordinary residual stationarity diagnostic. Use Engle–Granger rather than ordinary ADF critical values for formal residual-based cointegration inference.',
'Half-life (sessions)':'Estimated time for a mean-reverting AR(1) shock to halve. 5 sessions means roughly a week of common trading days; long half-life can imply more capital tied up. Undefined for nonstationary or nonpositive AR coefficients.',
'Log-price hedge beta':'Regression elasticity: a 1% move in X is associated with beta percent move in Y. Used for approximate relative-dollar hedging; not share units or guaranteed market-beta neutrality.',
'Normalised price distance (MSE)':'Mean squared gap between training prices divided by their own starting prices. Lower means closer historical normalised paths, not necessarily cointegration.',
}
PCT={'Total return','Annualised return','Max drawdown','Annualised volatility','Win rate','Time invested','Annualised turnover'}
def display(k,v):
    if not np.isfinite(v): return 'N/A'
    if k in PCT: return f'{v:.2%}'
    if k=='Trades': return str(int(v))
    if k in ('Trading costs','Borrow costs','Average trade P&L'): return f'{v:,.2f}'
    if k in ('Engle-Granger p-value','Residual ADF p-value (descriptive)','Normalised price distance (MSE)'): return f'{v:.5f}'
    return f'{v:.2f}'

def interpretation(m,refs):
    s=m['Sharpe (zero RF)']; ret=m['Total return']; dd=m['Max drawdown']; n=m['Trades']; b=refs.get('Sharpe (zero RF)',np.nan)
    level=('undefined because observed volatility is zero or insufficient' if not np.isfinite(s) else
           'negative' if s<0 else 'modest' if s<1 else 'strong' if s<2 else 'very strong' if s<3 else 'unusually high')
    relative=('The 50/50 reference Sharpe is undefined.' if not np.isfinite(b) else f'The matched-period 50/50 buy-and-hold Sharpe is {b:.2f}.')
    recovery=(1/(1+dd)-1) if -1<dd<0 else 0
    warning=' Fewer than 30 closed trades: treat the estimate as especially fragile.' if n<30 else ''
    return f'Net return {ret:.2%}. Sharpe {display("Sharpe (zero RF)",s)} is {level} by rough research conventions. {relative} Maximum drawdown {dd:.2%} implies {recovery:.2%} recovery from the trough to the prior peak. {n} closed trades.{warning} These are historical simulations, not evidence of future risk-adjusted returns.'

STYLE="""<style>
.stApp {background:#080b10}
[data-testid="stSidebar"] {background:#10151e;border-right:1px solid #263446}
[data-testid="stMetric"] {background:linear-gradient(145deg,#111a26,#0d121b);border:1px solid #263446;border-radius:8px;padding:14px 15px;min-height:110px}
[data-testid="stMetricValue"] {font-variant-numeric:tabular-nums;font-size:1.75rem;color:#e8f4ff}
[data-testid="stMetricLabel"] {color:#b4c6da;font-size:.81rem}
.block-container {padding-top:2rem;padding-bottom:3rem;max-width:1550px}
[data-testid="stTabs"] button {font-size:.87rem;font-weight:600}
.quant-header {border:1px solid #263446;border-left:4px solid #4bd8ca;background:linear-gradient(110deg,#111a26,#080b10);border-radius:8px;padding:22px 24px;margin-bottom:12px}
.quant-kicker {color:#4bd8ca;font-size:.72rem;letter-spacing:.18em;font-weight:700}
.quant-title {font-size:clamp(1.6rem,3vw,2.4rem);font-weight:750;color:#f0f5ff;margin:8px 0}
.quant-sub {font-size:.88rem;color:#a6bad1}
</style>"""
