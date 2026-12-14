import numpy as np
import pandas as pd
from sa_simple_28.engine import SYMBOLS,Settings,run,trend_benchmark
from sa_simple_28 import view
from streamlit.testing.v1 import AppTest
from pathlib import Path

def data():
    rng=np.random.default_rng(42); idx=pd.bdate_range('2018-01-01','2021-06-30')
    x=4+np.cumsum(rng.normal(0,.01,len(idx)))
    return pd.DataFrame({s:np.exp(x+rng.normal(0,.015,len(idx))) for s in SYMBOLS},index=idx)

def test_simple_causality_and_accounting():
    p=data(); l,q,r,curves,m,c=run(p)
    assert len(q)==2 and len(r)==12
    assert (q['Selection data end']<q['Trading start']).all()
    assert np.isclose(np.prod(1+l.Return)*100000,l.Equity.iloc[-1])
    p2=p.copy(); p2.loc['2021-04-01':,'PEP']*=1.2
    l2,q2,r2,curves2,_,_=run(p2)
    pd.testing.assert_frame_equal(l.loc[:'2021-03-31'],l2.loc[:'2021-03-31'])
    pd.testing.assert_frame_equal(r[r.Quarter=='2021Q1'],r2[r2.Quarter=='2021Q1'])
    assert (q['Selected pairs']<=3).all()

def test_trend_flat_until_next_close():
    p=data(); dates=p.index[-80:]
    a=trend_benchmark(p,dates,Settings())
    changed=p.copy(); changed.loc[dates[-1],'SPY']*=2
    b=trend_benchmark(changed,dates,Settings())
    pd.testing.assert_frame_equal(a.iloc[:-1],b.iloc[:-1])

def test_simple_preset(monkeypatch):
    monkeypatch.setattr(view,'fetch_prices',lambda *args:(data(),'USD'))
    app=AppTest.from_file(str(Path(__file__).resolve().parents[1]/'app.py'),default_timeout=120).run()
    app.button(key='example_simple').click().run(timeout=120)
    assert not app.exception and not app.error,[e.value for e in app.error]
    assert any(m.label=='Pairs portfolio' for m in app.metric)
