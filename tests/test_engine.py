import numpy as np
import pandas as pd
from dataclasses import replace
from engine import Config, METHODS, demo, backtest, metrics, scan


def test_all_models_and_ledger():
    p=demo()
    for name in METHODS:
        c=Config(method=name); l,s,t,d,cut=backtest(p,c)
        assert len(l)==480 and l.index[0]==cut
        assert np.isfinite(l.Equity).all() and (l.Equity>0).all()
        assert l.Position.iloc[-1]==0 and l.Position.iloc[0]==0
        assert (l.Fee>=0).all() and (l.Borrow>=0).all()
        assert np.isclose((1+l.Return).prod()*c.capital,l.Equity.iloc[-1])
        assert np.isclose(t.PnL.sum(),l.Equity.iloc[-1]-c.capital)
        assert metrics(l,t,c.capital)['Max drawdown']<=0


def test_future_data_cannot_change_past_signal_or_ledger():
    p=demo(); altered=p.copy(); altered.iloc[1000:,1]*=1.2
    for name in METHODS:
        c=Config(method=name); l,s,_,_,_=backtest(p,c); l2,s2,_,_,_=backtest(altered,c)
        pd.testing.assert_frame_equal(s.iloc[:1000],s2.iloc[:1000]); pd.testing.assert_frame_equal(l.loc[:p.index[999]],l2.loc[:p.index[999]])


def test_costs_reduce_equity_and_execution_delay():
    p=demo(); c=Config(); l,s,_,_,_=backtest(p,c); free,_,_,_,_=backtest(p,replace(c,cost_bps=0,borrow_pct=0))
    assert l.Equity.iloc[-1]<free.Equity.iloc[-1]
    assert np.array_equal(l.Position.iloc[:-1].to_numpy(),s.signal.shift(1).loc[l.index].iloc[:-1].to_numpy())


def test_scanner_training_only():
    p=demo(); p['third']=p.DEMO_X*np.exp(np.random.default_rng(10).normal(0,.01,len(p)))
    a=scan(p); p.iloc[900:,2]*=2; b=scan(p)
    pd.testing.assert_frame_equal(a,b); assert len(a)==3
    assert (a['Adjusted p-value (BY)']>=a['Engle-Granger p-value']).all()


def test_distance_equal_dollar_and_frozen_formation():
    p=demo(); c=Config(method='Distance pairs (Gatev)')
    l,s,_,_,cut=backtest(p,c)
    live=s.loc[cut:]
    assert (live.beta==1).all()
    assert np.allclose(live.target_x,-live.target_y)
    gap=p.iloc[:,1]/p.iloc[0,1]-p.iloc[:,0]/p.iloc[0,0]
    np.testing.assert_allclose(live.z,gap.loc[cut:]/gap.iloc[:720].std(ddof=1),rtol=1e-9,atol=1e-9)


def test_walk_forward_blocks_and_benchmarks():
    from engine import walk_forward, benchmark_curves, reference_metrics
    p=demo(); c=Config(); folds,wf=walk_forward(p,c)
    assert len(folds)==3 and len(wf)==480 and wf.index.is_unique
    assert (folds['Training end']<folds['Test start']).all()
    assert np.isclose(np.prod(1+folds['Total return'])*c.capital,wf.iloc[-1])
    refs=benchmark_curves(p,wf.index[0],c.capital)
    assert np.allclose(refs.iloc[0],c.capital)
    assert reference_metrics(refs['Cash (zero yield)'],c.capital)['Total return']==0


def test_cost_stress_monotonic():
    from engine import cost_stress
    results=cost_stress(demo(),Config())
    assert len(results)==4
    assert np.all(np.diff(results['Total return'])<=1e-10)
