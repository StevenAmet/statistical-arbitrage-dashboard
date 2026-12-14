import pandas as pd
import pytest
import market_data as md

def test_company_aliases_and_catalogue():
    assert md.normalize_symbols(['Apple','nvidia','META','NVDA'])==['AAPL','NVDA','META']
    assert 'Apple' in md.label('AAPL',md.CATALOG)
    assert 'NVIDIA' in md.label('NVDA',md.CATALOG)
    with pytest.raises(ValueError): md.normalize_symbols(['Unknown company name'])

def test_yahoo_fetch_and_currency_fallback(monkeypatch):
    class Ticker:
        def __init__(self,s): self.s=s; self.history_metadata={}; self.fast_info={'currency':'USD'}
        def history(self,**kwargs):
            assert kwargs['auto_adjust'] and kwargs['interval']=='1d'
            return pd.DataFrame({'Close':[1.,2.,3.]},index=pd.date_range('2020-01-01',periods=3,tz='America/New_York'))
    monkeypatch.setattr(md.yf,'Ticker',Ticker)
    p,unit=md.fetch_prices(['META','NVDA'],'2020-01-01','2020-02-01')
    assert unit=='USD' and list(p.columns)==['META','NVDA'] and len(p)==3
    assert p.index.tz is None

def test_yahoo_failure_identifies_ticker(monkeypatch):
    class Ticker:
        def __init__(self,s): pass
        def history(self,**kwargs): raise RuntimeError('429 rate limited')
    monkeypatch.setattr(md.yf,'Ticker',Ticker)
    with pytest.raises(ValueError,match='META.*429'):
        md.fetch_prices(['META','NVDA'],'2020-01-01','2020-02-01')

def test_remote_lookup_adds_listings(monkeypatch):
    class Search:
        def __init__(self,*args,**kwargs):
            self.quotes=[{'symbol':'7203.T','quoteType':'EQUITY','longname':'Toyota Motor','exchDisp':'Tokyo'}]
    monkeypatch.setattr(md.yf,'Search',Search)
    assert md.search_quotes('Toyota')['7203.T']=='Toyota Motor (Tokyo)'
