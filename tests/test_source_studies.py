import numpy as np
import pandas as pd
from source_studies import chan_example,gatev_figure

def test_chan_causal_returns_and_zero_initial_state():
    rng=np.random.default_rng(42); idx=pd.bdate_range('2006-04-26',periods=500)
    x=20+np.cumsum(rng.normal(0,.1,len(idx))); y=x+rng.normal(0,.2,len(idx))
    p=pd.DataFrame({'EWA':x,'EWC':y},index=idx)
    l,m=chan_example(p)
    assert l['Hedge shares'].iloc[0]==0
    assert l['Daily return'].iloc[0]==0
    changed=p.copy(); changed.iloc[400:,1]*=1.1
    other,_=chan_example(changed)
    pd.testing.assert_frame_equal(l.iloc[:400],other.iloc[:400])
    assert np.isfinite(m['APR'])

def test_gatev_original_window_and_final_liquidation():
    idx=pd.bdate_range('1962-08-01','1964-01-31')
    a=np.full(len(idx),100.); b=100+np.sin(np.arange(len(idx))/10)
    trading=idx>=pd.Timestamp('1963-08-01')
    b[trading]=100+5*np.sin(np.arange(trading.sum())/8)
    l,t,sd=gatev_figure(pd.DataFrame({'Kennecott':a,'Uniroyal':b},index=idx))
    assert len(t)>0 and sd>0 and l.Open.iloc[-1]==0
    assert np.isclose(t['PnL per $1 long'].sum(),l['Cumulative P&L per $1 long'].iloc[-1])
