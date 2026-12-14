from pathlib import Path
import pandas as pd
from streamlit.testing.v1 import AppTest
from engine import demo
import market_data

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
