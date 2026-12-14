import numpy as np
import pandas as pd
from dataclasses import replace
from sa_adaptive_27.engine import AdaptiveConfig,portfolio_backtest,validate_candidates,execute,model_grid,UNIVERSE
from sa_release_26.engine import signals,backtest

def prices():
    rng=np.random.default_rng(42); idx=pd.bdate_range('2016-01-01','2021-06-30'); x=4+np.cumsum(rng.normal(0,.01,len(idx)))
    z=np.zeros(len(idx))
    for i in range(1,len(idx)): z[i]=.6*z[i-1]+rng.normal(0,.02)
    return pd.DataFrame({'A':np.exp(x),'B':np.exp(x+z),'C':np.exp(x+rng.normal(0,.01,len(idx)))},index=idx)

def test_execution_matches_pair_engine():
    p=prices()[['A','B']].iloc[:700]; c=next(model_grid(AdaptiveConfig()))
    sig=signals(p,c,400)
    a,n=execute(p,sig,400,c.capital,c.cost_bps,c.borrow_pct)
    b,_,t,_,_=backtest(p,c,cut_override=400)
    np.testing.assert_allclose(a.Equity,b.Equity,rtol=1e-10)
    assert n==len(t)

def test_quarterly_causality_and_accounting():
    p=prices(); c=AdaptiveConfig(slots=2,shortlist=2,correlation_pool=3)
    l,q,s,m,_=portfolio_backtest(p,c,'2021-01-01')
    assert len(q)==2 and l.index.is_unique
    assert (q['Selection data end']<q['Trade start']).all()
    assert np.isclose(np.prod(1+l.Return)*c.capital,l.Equity.iloc[-1])
    assert np.isclose(np.prod(1+q['Net return'])*c.capital,l.Equity.iloc[-1])
    changed=p.copy(); changed.loc['2021-04-01':,'B']*=1.1
    l2,q2,s2,_,_=portfolio_backtest(changed,c,'2021-01-01')
    pd.testing.assert_frame_equal(l.loc[:'2021-03-31'],l2.loc[:'2021-03-31'])
    if not s.empty:
        for _,g in s.groupby('Quarter'):
            assert len(set(g.X)|set(g.Y))==2*len(g)
            assert g.Weight.sum()<=1
    assert len(UNIVERSE)==30

def test_cash_when_no_eligible():
    p=prices(); c=AdaptiveConfig(min_sharpe=1000,shortlist=1,correlation_pool=2)
    l,q,s,m,_=portfolio_backtest(p,c,'2021-01-01')
    assert s.empty and (l.Equity==c.capital).all()
    assert (q['Selected pairs']==0).all()
    assert m['Total return']==0
