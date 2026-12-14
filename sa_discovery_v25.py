"""Profitability-aware selection: no final holdout returns in ranking."""
from dataclasses import replace
import numpy as np
import pandas as pd
from sa_engine_v24 import scan,ranked_cointegration,backtest,metrics

def discover(prices,c,shortlist=40):
    """Fixed development split: first 2/3 of training for screening; last 1/3 for validation.
    Final holdout untouched until after the candidate has been locked.
    """
    p=prices.sort_index().replace([np.inf,-np.inf],np.nan).dropna()
    n=len(p); end=int(n*c.train_fraction); form=int(end*2/3)
    if form<max(80,c.window+20) or end-form<30 or n-end<30:
        raise ValueError('Need more observations for formation, validation and final test.')
    # Explicitly slice before any discovery/statistics. Scan's fractional split is exact.
    rank=ranked_cointegration(scan(p.iloc[:form],1.0))
    rank['Shortlisted']=False
    rank['Validation return']=np.nan; rank['Validation Sharpe']=np.nan
    rank['Validation drawdown']=np.nan; rank['Validation trades']=np.nan
    rank['Double-cost return']=np.nan; rank['Eligible']=False; rank['Screen status']='Outside shortlist'
    # Positive training hedge beta is required by this engine.
    candidate=rank[(rank['Log-price hedge beta']>0)&np.isfinite(rank['Engle-Granger p-value'])].head(shortlist)
    for i,r in candidate.iterrows():
        rank.loc[i,'Shortlisted']=True
        q=p[[r.X,r.Y]].iloc[:end]
        try:
            l,_,t,_,_=backtest(q,c,cut_override=form); m=metrics(l,t,c.capital)
            cc=replace(c,cost_bps=c.cost_bps*2,borrow_pct=c.borrow_pct*2)
            ls,_,ts,_,_=backtest(q,cc,cut_override=form); stressed=metrics(ls,ts,c.capital)['Total return']
            ret=m['Total return']; sh=m['Sharpe (zero RF)']; dd=m['Max drawdown']; nt=m['Trades']
            # Thresholds set before final evaluation. Raw/adjusted p-values remain visible,
            # but a static p-value is not a universal requirement of dynamic trading.
            ok=bool(ret>0 and np.isfinite(sh) and sh>=.5 and dd>=-.20 and nt>=5 and stressed>0)
            rank.loc[i,['Validation return','Validation Sharpe','Validation drawdown','Validation trades','Double-cost return']]=[ret,sh,dd,nt,stressed]
            rank.loc[i,'Eligible']=ok
            rank.loc[i,'Screen status']='Pass' if ok else 'Fails validation hurdles'
        except (ValueError,IndexError,np.linalg.LinAlgError) as exc:
            rank.loc[i,'Screen status']='Unavailable: '+str(exc)
    rank=rank.sort_values(['Eligible','Validation Sharpe','Validation return','Engle-Granger p-value','X','Y'],ascending=[False,False,False,True,True,True],na_position='last',kind='stable').reset_index(drop=True)
    passing=rank[rank.Eligible]
    chosen=None if passing.empty else (passing.iloc[0].X,passing.iloc[0].Y)
    return rank,chosen,form,end

def criteria_text():
    return ('Screen all pairs using formation-only cointegration, then test up to 40 candidates with positive hedge beta in validation. '
            'Eligibility: net validation return > 0, Sharpe ≥ 0.5, maximum drawdown no worse than −20%, at least five closed trades, '
            'and positive return at double trading/borrow costs. Rank eligible candidates by validation Sharpe, then return, then formation p-value. '
            'Cointegration p-values (raw and BY adjusted) remain diagnostics; a validation pass is not statistical proof. '
            'If no candidate qualifies, stay in cash. The final holdout is not used to select the pair.')
