from pathlib import Path
import pandas as pd
from streamlit.testing.v1 import AppTest
from engine import demo
from sa_release_26 import market_data

APP=Path(__file__).resolve().parents[1]/'app.py'

def test_demo_app_smoke():
    app=AppTest.from_file(str(APP),default_timeout=120).run()
    assert not app.exception
    app.button(key='run_research').click().run(timeout=120)
    assert not app.exception
    assert not app.error, [e.value for e in app.error]
    assert any('Sharpe' in m.label for m in app.metric)

def test_yahoo_meta_nvda_scanner(monkeypatch):
    def fake_prices(tickers,start,end):
        assert tuple(tickers)==('META','NVDA')
        p=demo(); p.columns=list(tickers)
        return p,'USD'
    monkeypatch.setattr(market_data,'fetch_prices',fake_prices)
    app=AppTest.from_file(str(APP),default_timeout=120).run()
    app.radio(key='research_mode').set_value('Pair Scanner').run()
    app.radio(key='data_source').set_value('Yahoo Finance').run()
    picker=app.multiselect(key='symbols_scanner')
    assert picker.value==['META','NVDA']
    assert any('NVIDIA' in str(option) for option in picker.options)
    assert any('Apple' in str(option) for option in picker.options)
    app.button(key='run_research').click().run(timeout=120)
    assert not app.exception
    assert not app.error, [e.value for e in app.error]
    assert any('META / NVDA' in s.value for s in app.subheader)
    assert any('Sharpe' in m.label for m in app.metric)
    assert any('automatically' in s.value for s in app.info)

def test_provider_failure_visible(monkeypatch):
    def fail(tickers,start,end): raise ValueError('Simulated Yahoo rate limit')
    monkeypatch.setattr(market_data,'fetch_prices',fail)
    app=AppTest.from_file(str(APP),default_timeout=120).run()
    app.radio(key='data_source').set_value('Yahoo Finance').run()
    app.button(key='run_research').click().run(timeout=120)
    assert not app.exception
    assert any('Simulated Yahoo rate limit' in e.value for e in app.error)
    assert not app.metric


def test_all_example_buttons_apply_settings_and_run(monkeypatch):
    from sa_release_26.presets import EXAMPLES
    calls=[]
    def fake_prices(tickers,start,end):
        calls.append((tuple(tickers),start,end))
        p=demo(); p.columns=list(tickers)
        return p,'USD'
    monkeypatch.setattr(market_data,'fetch_prices',fake_prices)
    app=AppTest.from_file(str(APP),default_timeout=120).run()
    for ex in EXAMPLES:
        app.button(key='example_'+ex.id).click().run(timeout=120)
        assert not app.exception
        assert not app.error, [e.value for e in app.error]
        assert app.radio(key='research_mode').value=='Pairs Trading Lab'
        assert app.radio(key='data_source').value=='Yahoo Finance'
        assert app.multiselect(key='symbols_lab').value==list(ex.tickers)
        assert app.selectbox(key='model').value==ex.method
        assert app.slider(key='entry_z').value==ex.entry
        assert app.date_input(key='start_date').value.isoformat()==ex.start
        assert app.date_input(key='end_date').value.isoformat()==ex.end
        assert any(' / '.join(ex.tickers) in s.value for s in app.subheader)
    assert calls==[(ex.tickers,ex.start,ex.end) for ex in EXAMPLES]


def test_discovery_preset(monkeypatch):
    from sa_release_26.presets import DISCOVERY
    import numpy as np
    def fake_prices(tickers,start,end):
        p=demo(); rng=np.random.default_rng(42)
        out=pd.DataFrame(index=p.index)
        for i,ticker in enumerate(tickers):
            out[ticker]=p.DEMO_X*np.exp(rng.normal(0,.01+i*.001,len(p)))
        return out,'USD'
    monkeypatch.setattr(market_data,'fetch_prices',fake_prices)
    app=AppTest.from_file(str(APP),default_timeout=240).run()
    app.button(key='example_discovery').click().run(timeout=240)
    assert not app.exception
    assert not app.error, [e.value for e in app.error]
    assert app.radio(key='research_mode').value=='Pair Scanner'
    assert app.multiselect(key='symbols_scanner').value==list(DISCOVERY.tickers)
    assert any(m.label=='Pairs tested' and m.value=='190' for m in app.metric)


def test_gatev_example_returns_results(monkeypatch):
    def fake_prices(tickers,start,end):
        p=demo(); p.columns=list(tickers); return p,'USD'
    monkeypatch.setattr(market_data,'fetch_prices',fake_prices)
    app=AppTest.from_file(str(APP),default_timeout=120).run()
    app.button(key='example_gatev').click().run(timeout=120)
    assert not app.exception and not app.error
    assert any('KO / PEP' in x.value for x in app.subheader)
