import io
from dataclasses import asdict
import numpy as np
import pandas as pd
import streamlit as st
import yfinance as yf
from engine import Config, METHODS, backtest, metrics, scan, demo

st.set_page_config(page_title='Statistical Arbitrage & Algorithmic Trading',layout='wide')
st.title('Statistical Arbitrage & Algorithmic Trading')
st.caption('Dynamic pairs research | Causal daily backtesting | Created by Steven Amet')
st.info('Research only. Simulated long/short strategies, not live trading or investment recommendations. Synthetic demo data is explicitly labelled.')

@st.cache_data(ttl=3600,show_spinner=False)
def download(tickers, start, end):
    frames=[]; currencies=[]
    for t in tickers:
        obj=yf.Ticker(t); h=obj.history(start=start,end=end,auto_adjust=True,raise_errors=True)
        if h.empty: raise ValueError(f'No price history for {t}.')
        cur=obj.history_metadata.get('currency')
        if not cur: raise ValueError(f'Could not verify currency for {t}. Use a same-currency CSV instead.')
        currencies.append(cur)
        s=h.Close.rename(t); s.index=pd.DatetimeIndex(s.index).tz_localize(None).normalize(); frames.append(s)
    if len(set(currencies))!=1: raise ValueError(f'Mixed quote currencies {currencies}. Convert to a common currency before uploading CSV.')
    return pd.concat(frames,axis=1).sort_index().dropna(),currencies[0]


def report(pair, c, m, d, cut):
    p=d['Engle-Granger p-value']; h=d['Half-life (sessions)']; sharpe=m['Sharpe (zero RF)']; total=m['Total return']; dd=m['Max drawdown']
    return (f'{pair}: {c.method}. The training-only Engle–Granger p-value is {p:.4f}, '+
            ('below' if p<.05 else 'not below')+' the conventional 5% threshold. This is evidence about the fitted relationship, not a guarantee of persistence. '+
            f'Estimated training half-life: {h:.1f} common sessions (NaN means a valid stationary AR(1) half-life was not estimated). '+
            f'The holdout starts {cut:%Y-%m-%d}. After modeled costs the total return is {total:.2%}, Sharpe {sharpe:.2f} and maximum drawdown {dd:.2%}. '+
            f'{m["Trades"]} closed round trips were recorded; fees {m["Trading costs"]:,.2f}, borrow {m["Borrow costs"]:,.2f}. '+
            'A positive return is not proof of robustness. Test a new untouched time period and higher friction before drawing conclusions. Repeated holdout tuning invalidates its status as unseen data.')


def excel_bytes(p, c, ledger, sig, trades, m, d, narrative, comparisons, unit, source):
    buf=io.BytesIO()
    with pd.ExcelWriter(buf,engine='xlsxwriter',engine_kwargs={'options':{'strings_to_formulas':False,'strings_to_urls':False}}) as w:
        sheets={'Research summary':pd.DataFrame({'Research notes':[narrative],'Capital unit':[unit],'Data source':[source]}),
                'Settings':pd.DataFrame(asdict(c).items(),columns=['Parameter','Value']),
                'Performance':pd.DataFrame(m.items(),columns=['Metric','Value']),
                'Training diagnostics':pd.DataFrame(d.items(),columns=['Metric','Value']),
                'Model comparison':comparisons,'Daily ledger':ledger.reset_index(),'Signals':sig.reset_index(),'Prices':p.reset_index(),'Trades':trades}
        for name,df in sheets.items():
            df.to_excel(w,sheet_name=name,index=False); ws=w.sheets[name]; ws.freeze_panes(1,0); ws.autofilter(0,0,len(df),len(df.columns)-1)
            ws.set_column(0,len(df.columns)-1,23)
            if name=='Research summary':
                ws.set_column(0,0,105,w.book.add_format({'text_wrap':True,'valign':'top'})); ws.set_row(1,145)
            if name=='Performance':
                ws.set_column(0,0,31); pct=w.book.add_format({'num_format':'0.00%'}); num=w.book.add_format({'num_format':'0.00'})
                for i,(k,v) in enumerate(m.items(),1):
                    if np.isfinite(v): ws.write_number(i,1,v,pct if k in ['Total return','Annualised return','Annualised volatility','Max drawdown','Win rate'] else num)
    return buf.getvalue()

with st.sidebar:
    st.header('Research settings')
    mode=st.radio('Mode',['Pairs Trading Lab','Pair Scanner'])
    source=st.radio('Data source',['Synthetic demo','Yahoo Finance','CSV upload'])
    upload=None; tickers=[]; confirmed=True
    if source=='Yahoo Finance':
        tickers=st.text_input('Tickers (comma separated)', 'EWA,EWC' if mode=='Pairs Trading Lab' else 'EWA,EWC,EWU,EWG,EWQ').upper().split(',')
        tickers=list(dict.fromkeys(t.strip() for t in tickers if t.strip()))
        start=st.date_input('Start date',pd.Timestamp.today().date()-pd.Timedelta(days=365*5)); end=st.date_input('End date (exclusive)',pd.Timestamp.today().date())
    elif source=='CSV upload':
        upload=st.file_uploader('CSV: Date column plus one column per ticker',type=['csv']); confirmed=st.checkbox('Prices share the same currency and are split/dividend adjusted'); unit=st.text_input('Capital currency / unit','EUR')
    method=st.selectbox('Model',METHODS); window=st.slider('Calibration / rolling window',20,180,60,10)
    entry=st.slider('Entry |Z|',.5,4.,2.,.25); exit_=st.slider('Exit |Z|',0.,1.5,.25,.25); stop=st.slider('Stop |Z|',2.5,8.,4.,.25)
    delta=st.select_slider('Kalman adaptation (delta)',options=[.00001,.0001,.001,.01,.05],value=.0001)
    capital=st.number_input('Starting capital (quote currency units)',1000.,100000000.,100000.,1000.)
    gross=st.slider('Gross exposure multiple',.25,2.,1.,.25); fees=st.number_input('Trading cost (bps per leg notional)',0.,100.,5.); borrow=st.number_input('Annual short borrow cost (%)',0.,100.,2.)
    train=st.slider('Training fraction',.4,.8,.6,.05); max_hold=st.slider('Maximum holding sessions',5,120,40)
    compare=st.checkbox('Compare all five models on same holdout',True)
    run=st.button('Run research',type='primary')

if run:
    try:
        c=Config(method,window,entry,exit_,stop,delta,capital,gross,fees,borrow,train,max_hold)
        if source=='Synthetic demo':
            p=demo(); unit='DEMO units'
            if mode=='Pair Scanner':
                rng=np.random.default_rng(17); p['DEMO_Z']=np.exp(4+np.cumsum(rng.normal(0,.01,len(p)))); p['DEMO_W']=p.DEMO_X*np.exp(rng.normal(0,.015,len(p)))
        elif source=='CSV upload':
            if not confirmed or upload is None: raise ValueError('Upload a CSV and confirm common currency and adjusted prices.')
            p=pd.read_csv(upload,parse_dates=['Date']).set_index('Date').apply(pd.to_numeric,errors='coerce').dropna().sort_index(); p=p.loc[~p.index.duplicated(keep='last')]
        else:
            if not 2<=len(tickers)<=20: raise ValueError('Enter 2–20 unique tickers.')
            if start>=end: raise ValueError('End date must be after start date.')
            with st.spinner('Retrieving adjusted daily prices...'): p,unit=download(tuple(tickers),str(start),str(end))
        if not 2<=p.shape[1]<=20: raise ValueError('Provide 2–20 series.')
        if len(p)<100: raise ValueError('Fewer than 100 common valid daily observations.')
        if mode=='Pairs Trading Lab' and p.shape[1]!=2: raise ValueError('Pairs Lab requires exactly two tickers or CSV columns.')
        st.session_state['research']=(p,c,unit,source,mode,compare)
    except Exception as e:
        st.session_state.pop('research',None); st.error(str(e))

if 'research' not in st.session_state:
    st.markdown('### Start with the synthetic demo\nRun research from the sidebar, or enter two real tickers. The demo is deliberately generated with a mean-reverting relationship and is not evidence of live performance.')
    st.stop()
p,c,unit,source,mode,compare=st.session_state['research']; st.caption(f'Active run: {source} | {unit} | {c.method} | {p.index.min():%Y-%m-%d} to {p.index.max():%Y-%m-%d} | {len(p):,} common sessions. Change settings and click Run research to refresh.')
try:
    if mode=='Pair Scanner':
        st.subheader('Training-only pair discovery')
        ranking=scan(p,c.train_fraction); st.dataframe(ranking,use_container_width=True,hide_index=True)
        st.download_button('Download scanner results',ranking.to_csv(index=False),'pair_scan.csv','text/csv')
        st.caption('Sorted by training Engle–Granger p-value; BY correction controls false discovery under dependent tests. No holdout returns enter the ranking. Repeatedly examining holdout pairs may introduce selection bias.')
        choices=list(zip(ranking.X,ranking.Y)); pair=st.selectbox('Choose pair for holdout evaluation',choices,format_func=lambda x:f'{x[0]} / {x[1]}'); p=p[list(pair)]
    ledger,sig,trades,d,cut=backtest(p,c); m=metrics(ledger,trades,c.capital); pair=' / '.join(p.columns)
    st.subheader(pair+' — holdout results')
    tabs=st.tabs(['Executive summary','Signals & hedge ratio','Model comparison','Diagnostics & learning','Trade ledger / export'])
    narrative=report(pair,c,m,d,cut)
    with tabs[0]:
        for cols,keys in [(st.columns(4),['Total return','Annualised return','Sharpe (zero RF)','Max drawdown']),(st.columns(4),['Annualised volatility','Sortino (zero target)','Trades','Win rate'])]:
            for col,k in zip(cols,keys):
                v=m[k]; col.metric(k, ('N/A' if not np.isfinite(v) else f'{v:.2%}' if k in ['Total return','Annualised return','Max drawdown','Annualised volatility','Win rate'] else f'{v:.2f}' if k!='Trades' else str(v)))
        st.markdown('#### Research interpretation (deterministic agent)'); st.write(narrative)
        benchmark=p.loc[cut:]/p.loc[cut]; equity=pd.concat([(ledger.Equity/c.capital).rename('Strategy'),benchmark],axis=1); st.line_chart(equity)
        st.caption('Growth of one unit of capital. Individual assets are unhedged buy-and-hold references, not risk-matched benchmarks.')
        st.markdown('#### Drawdown'); st.line_chart((ledger.Equity/np.maximum.accumulate(np.r_[c.capital,ledger.Equity.to_numpy()])[1:]-1).rename('Drawdown'))
    with tabs[1]:
        st.line_chart(p/p.iloc[0]); st.markdown('#### Standardised signal and thresholds'); scores=sig.loc[cut:,'z'].rename('Signal').to_frame(); scores['Short entry']=c.entry; scores['Long entry']=-c.entry; scores['Mean']=0.; st.line_chart(scores)
        st.markdown('#### Dynamic hedge beta'); st.line_chart(sig.beta); st.markdown('#### Executed portfolio weights'); st.line_chart(ledger[['Weight X','Weight Y']]); st.dataframe(sig.loc[cut:].query("event != ''")[['z','beta','event']],use_container_width=True)
        st.caption('Positive signal means Y is expensive relative to X; short spread means short Y, long X. Model beta is a log-price elasticity used for approximate dollar hedging, not a share ratio. Orders use the previous common session’s signal and execute at the next close.')
    rows=[]; curves={}; errors=[]
    for method_ in (METHODS if compare else (c.method,)):
        try:
            cc=Config(**{**asdict(c),'method':method_}); l,_,t,_,_=backtest(p,cc); rows.append({'Model':method_,**metrics(l,t,cc.capital)}); curves[method_]=l.Equity/cc.capital
        except Exception as e: errors.append(f'{method_}: {e}')
    comparisons=pd.DataFrame(rows)
    with tabs[2]:
        st.line_chart(pd.DataFrame(curves)); st.dataframe(comparisons,hide_index=True,use_container_width=True)
        st.caption('Comparison is exploratory, not a method-selection guarantee. Selecting a winner on this holdout requires a fresh test period. Each model starts flat at the holdout boundary.')
        for error in errors: st.warning(error)
    with tabs[3]:
        st.dataframe(pd.DataFrame(d.items(),columns=['Training diagnostic','Value']),hide_index=True)
        st.markdown('''**Cointegration:** Tests whether a fitted log-price combination is stationary; a low Engle–Granger p-value rejects the no-cointegration null under assumptions. Correlation alone is not sufficient. The ordinary residual ADF p-value is descriptive and is not a valid replacement for Engle–Granger critical values.

**Half-life:** Estimated sessions for an AR(1) deviation to halve; only defined here for a positive stationary coefficient less than one.

**Kalman Filter:** Predicts the log-price relationship, scores the innovation relative to predicted uncertainty and updates its hedge beta. The process and measurement noise are calibrated using only the initial training window.

**Rolling OLS / fixed OLS:** Regression using the preceding rolling window or the full training sample, respectively. Bollinger ratio uses a fixed unit log-price beta. OU spread estimates an AR(1) equilibrium and volatility from prior observations.

**Annualised return:** Compounded equity growth scaled to 252 sessions per year. Sharpe is annualised mean daily excess return over a zero risk-free rate divided by volatility. Sortino uses downside deviations from zero. Maximum drawdown is the worst decline from a prior equity peak. Win rate counts profitable closed round trips after costs.

**Assumptions:** Common-date adjusted daily closes; one common-session execution delay; daily target rebalancing; no interest on cash, dividends represented via adjusted prices, constant borrow cost, no margin calls, market impact or borrow availability. Same quote currency only. Cross-market close timing, corporate actions, data errors and changing borrow terms can affect real results. No true intraday execution or automatic order placement.''')
    with tabs[4]:
        st.dataframe(trades,hide_index=True,use_container_width=True); st.dataframe(ledger,use_container_width=True)
        st.download_button('Download Excel research report',excel_bytes(p,c,ledger,sig,trades,m,d,narrative,comparisons,unit,source),'pairs_research.xlsx','application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
except Exception as e:
    st.error(f'Research failed: {e}')
