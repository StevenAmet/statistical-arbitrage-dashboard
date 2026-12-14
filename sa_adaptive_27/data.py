"""Curated starter catalogue plus on-demand Yahoo search; no paid API."""
import re

import pandas as pd
import numpy as np
import yfinance as yf

# A small, maintained starter list rather than an exhaustive exchange directory.
CATALOG = {
    'AAPL':'Apple Inc.', 'MSFT':'Microsoft Corporation', 'NVDA':'NVIDIA Corporation',
    'META':'Meta Platforms (Facebook)', 'AMZN':'Amazon.com', 'GOOG':'Alphabet Class C (Google)',
    'GOOGL':'Alphabet Class A (Google)', 'TSLA':'Tesla', 'AMD':'Advanced Micro Devices',
    'AVGO':'Broadcom', 'INTC':'Intel', 'QCOM':'Qualcomm', 'MU':'Micron Technology',
    'ARM':'Arm Holdings ADR', 'TSM':'Taiwan Semiconductor ADR', 'ASML':'ASML Holding ADR',
    'ORCL':'Oracle', 'CRM':'Salesforce', 'ADBE':'Adobe', 'IBM':'IBM', 'CSCO':'Cisco',
    'NFLX':'Netflix', 'NOW':'ServiceNow', 'NET':'Cloudflare', 'NEE':'NextEra Energy',
    'NKE':'Nike', 'NVO':'Novo Nordisk ADR', 'NEM':'Newmont', 'NDAQ':'Nasdaq Inc.',
    'NOC':'Northrop Grumman', 'NSC':'Norfolk Southern', 'NTAP':'NetApp',
    'APO':'Apollo Global Management', 'APP':'AppLovin', 'APD':'Air Products and Chemicals',
    'APTV':'Aptiv', 'AMAT':'Applied Materials', 'LRCX':'Lam Research', 'KLAC':'KLA',
    'PLTR':'Palantir Technologies', 'SNOW':'Snowflake', 'PANW':'Palo Alto Networks',
    'CRWD':'CrowdStrike', 'UBER':'Uber Technologies', 'SHOP':'Shopify',
    'V':'Visa', 'MA':'Mastercard', 'PYPL':'PayPal', 'AXP':'American Express',
    'JPM':'JPMorgan Chase', 'BAC':'Bank of America', 'C':'Citigroup',
    'WFC':'Wells Fargo', 'GS':'Goldman Sachs', 'MS':'Morgan Stanley', 'BLK':'BlackRock',
    'BX':'Blackstone', 'KKR':'KKR & Co.', 'COF':'Capital One', 'SCHW':'Charles Schwab',
    'BRK-B':'Berkshire Hathaway Class B', 'KO':'Coca-Cola', 'PEP':'PepsiCo',
    'PG':'Procter & Gamble', 'WMT':'Walmart', 'COST':'Costco', 'TGT':'Target',
    'MCD':'McDonalds', 'SBUX':'Starbucks', 'HD':'Home Depot', 'LOW':'Lowes',
    'XOM':'Exxon Mobil', 'CVX':'Chevron', 'COP':'ConocoPhillips', 'OXY':'Occidental Petroleum',
    'SLB':'SLB', 'LLY':'Eli Lilly', 'JNJ':'Johnson & Johnson', 'PFE':'Pfizer',
    'MRK':'Merck', 'ABBV':'AbbVie', 'UNH':'UnitedHealth Group', 'TMO':'Thermo Fisher Scientific',
    'CAT':'Caterpillar', 'DE':'Deere', 'GE':'GE Aerospace', 'BA':'Boeing', 'RTX':'RTX',
    'DIS':'Walt Disney', 'CMCSA':'Comcast', 'T':'AT&T', 'VZ':'Verizon',
    'F':'Ford', 'GM':'General Motors', 'RIVN':'Rivian',
    'AIBG.IR':'AIB Group (Dublin)', 'BIRG.IR':'Bank of Ireland Group (Dublin)',
    'UPR.IR':'Uniphar (Dublin)', 'GVR.IR':'Glenveagh Properties (Dublin)',
    'OIZ.IR':'Origin Enterprises (Dublin)', 'KRZ.IR':'Kerry Group (Dublin)',
    'RYA.IR':'Ryanair (Dublin)', 'CRH':'CRH', 'DCC.L':'DCC (London)',
    'BARC.L':'Barclays (London)', 'LLOY.L':'Lloyds Banking Group (London)',
    'NWG.L':'NatWest Group (London)', 'HSBA.L':'HSBC (London)', 'STAN.L':'Standard Chartered (London)',
    'SHEL.L':'Shell (London)', 'BP.L':'BP (London)', 'AZN.L':'AstraZeneca (London)',
    'ULVR.L':'Unilever (London)', 'RIO.L':'Rio Tinto (London)', 'VOD.L':'Vodafone (London)',
    'BNP.PA':'BNP Paribas (Paris)', 'GLE.PA':'Societe Generale (Paris)',
    'ACA.PA':'Credit Agricole (Paris)', 'SAN.MC':'Banco Santander (Madrid)',
    'BBVA.MC':'BBVA (Madrid)', 'DBK.DE':'Deutsche Bank (Xetra)',
    'SAP.DE':'SAP (Xetra)', 'SIE.DE':'Siemens (Xetra)', 'ASML.AS':'ASML (Amsterdam)',
    'MC.PA':'LVMH (Paris)', 'OR.PA':'LOreal (Paris)', 'AIR.PA':'Airbus (Paris)',
    'NESN.SW':'Nestle (Zurich)', 'NOVN.SW':'Novartis (Zurich)',
    'SPY':'SPDR S&P 500 ETF', 'VOO':'Vanguard S&P 500 ETF', 'IVV':'iShares Core S&P 500 ETF',
    'QQQ':'Invesco QQQ Nasdaq-100 ETF', 'IWM':'iShares Russell 2000 ETF',
    'DIA':'SPDR Dow Jones ETF', 'VTI':'Vanguard Total Stock Market ETF',
    'EWA':'iShares MSCI Australia ETF', 'EWC':'iShares MSCI Canada ETF',
    'EWU':'iShares MSCI United Kingdom ETF', 'EWG':'iShares MSCI Germany ETF',
    'EWQ':'iShares MSCI France ETF', 'EWH':'iShares MSCI Hong Kong ETF',
    'EWJ':'iShares MSCI Japan ETF', 'EEM':'iShares Emerging Markets ETF',
    'EFA':'iShares MSCI EAFE ETF', 'VEA':'Vanguard FTSE Developed Markets ETF',
    'VWO':'Vanguard FTSE Emerging Markets ETF', 'GLD':'SPDR Gold Shares',
    'SLV':'iShares Silver Trust', 'USO':'United States Oil Fund',
    'TLT':'iShares 20+ Year Treasury Bond ETF', 'IEF':'iShares 7–10 Year Treasury Bond ETF',
    'AGG':'iShares Core US Aggregate Bond ETF', 'HYG':'iShares High Yield Corporate Bond ETF',
    'LQD':'iShares Investment Grade Corporate Bond ETF', 'XLF':'Financial Select Sector SPDR',
    'XLK':'Technology Select Sector SPDR', 'XLE':'Energy Select Sector SPDR',
    'XLV':'Health Care Select Sector SPDR', 'XLI':'Industrial Select Sector SPDR',
    'SMH':'VanEck Semiconductor ETF', 'SOXX':'iShares Semiconductor ETF',
    'BTC-USD':'Bitcoin / USD', 'ETH-USD':'Ethereum / USD',
}
ALIASES={'APPLE':'AAPL','NVIDIA':'NVDA','META PLATFORMS':'META','FACEBOOK':'META','GOOGLE':'GOOGL','MICROSOFT':'MSFT','AMAZON':'AMZN'}

def label(symbol, directory):
    return f'{symbol} — {directory.get(symbol, "Custom symbol")}'

def normalize_symbols(values):
    out=[]
    for raw in values:
        s=str(raw).strip().upper()
        s=ALIASES.get(s,s)
        if not s: continue
        if not re.fullmatch(r'[A-Z0-9.^=\-]{1,30}',s):
            raise ValueError(f'Cannot recognise "{raw}" as a ticker. Use company lookup to select its listed symbol.')
        if s not in out: out.append(s)
    return out

def search_quotes(query):
    q=str(query).strip()
    if not q: return {}
    results={}
    for symbol,name in CATALOG.items():
        if q.casefold() in symbol.casefold() or q.casefold() in name.casefold():
            results[symbol]=name
    # Return local matches if external lookup fails; otherwise propagate a clear error.
    try:
        for item in yf.Search(q,max_results=15,news_count=0,lists_count=0,
                              enable_fuzzy_query=True,timeout=10).quotes:
            symbol=str(item.get('symbol') or '').strip().upper()
            if not symbol or item.get('quoteType') not in ('EQUITY','ETF','MUTUALFUND','INDEX','CRYPTOCURRENCY','FUTURE','CURRENCY'): continue
            name=item.get('longname') or item.get('shortname') or symbol
            exchange=item.get('exchDisp') or item.get('exchange') or ''
            results[symbol]=f'{name} ({exchange})' if exchange else name
    except Exception as exc:
        if not results: raise ValueError(f'Yahoo symbol lookup unavailable: {exc}. Use the built-in list or an exact ticker.') from exc
    return results

def fetch_prices(tickers,start,end,adjusted=True):
    tickers=normalize_symbols(tickers)
    if not 2<=len(tickers)<=50: raise ValueError('Select 2–50 distinct listed symbols.')
    frames=[]; currencies=[]
    for ticker in tickers:
        try:
            obj=yf.Ticker(ticker)
            h=obj.history(start=start,end=end,interval='1d',auto_adjust=adjusted,
                          actions=False,timeout=15,raise_errors=True)
            if h.empty or 'Close' not in h: raise ValueError('No adjusted close history returned')
            try: currency=(obj.history_metadata or {}).get('currency')
            except Exception: currency=None
            if not currency:
                try: currency=obj.fast_info['currency']
                except Exception: currency=None
            if not currency: raise ValueError('Could not verify the quote currency')
            s=pd.to_numeric(h['Close'],errors='coerce').rename(ticker)
            s.index=pd.DatetimeIndex(s.index).tz_localize(None).normalize()
            s=s.loc[~s.index.duplicated(keep='last')].sort_index().replace([np.inf,-np.inf],np.nan).dropna()
            s=s[s>0]
            if s.empty: raise ValueError('No valid positive closing prices')
            frames.append(s); currencies.append(str(currency))
        except Exception as exc:
            raise ValueError(f'Yahoo Finance could not load {ticker}: {exc}. Check the symbol and date range, retry if Yahoo is rate-limiting, or upload a same-currency adjusted-price CSV.') from exc
    if len(set(currencies))!=1:
        raise ValueError(f'Mixed quote currencies: {dict(zip(tickers,currencies))}. Convert prices to one currency before uploading CSV.')
    p=pd.concat(frames,axis=1,join='inner').sort_index().dropna()
    if p.empty: raise ValueError('The selected instruments have no overlapping valid trading dates.')
    return p,currencies[0]
