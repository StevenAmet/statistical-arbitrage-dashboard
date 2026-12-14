"""One-click simple portfolio and trend comparison."""
from datetime import date
import io
import pandas as pd
import streamlit as st
from .engine import PAIRS,SYMBOLS,START,END,TEST_START,Settings,run
from sa_release_26.market_data import fetch_prices
from sa_release_26.research_ui import display,HELP

@st.cache_data(ttl=1800,show_spinner=False)
def load(start,end):
    return fetch_prices(SYMBOLS,start,end)

@st.cache_data(show_spinner=False)
def calculate(p,settings,test):
    return run(p,Settings(**settings),test)

def render():
    st.subheader('Simple systematic research')
    st.caption('Six economically related pairs • one fixed rule • separate trend comparison')
    with st.sidebar:
        st.header('Simple strategy settings')
        start=st.date_input('History start',date.fromisoformat(START),min_value=date(1990,1,1),key='simple_start')
        end=st.date_input('End date (exclusive)',date.fromisoformat(END),min_value=date(1990,1,1),key='simple_end')
        test=st.date_input('First trading quarter',date.fromisoformat(TEST_START),min_value=date(1990,1,1),key='simple_test')
        capital=st.number_input('Starting capital',1000.,100000000.,100000.,1000.,key='simple_capital')
        fee=st.number_input('Trading cost (bps)',0.,100.,5.,key='simple_fee')
        borrow=st.number_input('Annual short borrow (%)',0.,100.,2.,key='simple_borrow')
        st.caption('Up to three equal capital sleeves; fixed rules, no model optimisation.')
        go=st.button('Run simple research',type='primary',key='simple_run')
    st.markdown('**Pairs:** '+', '.join(a+' / '+b for a,b in PAIRS)+'.')
    st.markdown('**Mean reversion:** 60-session log-price ratio z-score, entry at ±2, exit near zero (0.25), adverse stop at 4, maximum hold 40 sessions, equal-dollar long/short. The four previous quarters are tested using identical flat-to-flat trading. Select up to three pairs with positive combined net and double-cost returns, at least two profitable quarters and four completed trades. Rank by net validation return. Unused sleeves hold zero-yield cash.')
    st.caption('Trend comparison: SPY above its trailing 200-session moving average = long; otherwise cash. Both use next-close execution. The trend strategy is directional, not statistical arbitrage, and has different risk.')
    auto=st.session_state.pop('simple_auto',False)
    if go or auto:
        st.session_state.pop('simple_result',None); st.session_state.pop('simple_error',None)
        try:
            if not start<test<end or (pd.Timestamp(test)-pd.Timestamp(start)).days<730: raise ValueError('Allow at least two years of history before trading.')
            settings=dict(capital=capital,fee=fee,borrow=borrow,slots=3)
            with st.spinner('Loading prices and running fixed trading rules...'):
                p,unit=load(str(start),str(end)); result=calculate(p,settings,str(test))
            st.session_state['simple_result']=(result,unit,settings,str(start),str(end),str(test))
        except Exception as exc: st.session_state['simple_error']=str(exc)
    if 'simple_error' in st.session_state: st.error(st.session_state['simple_error'])
    if 'simple_result' not in st.session_state: return
    (l,q,r,curves,summary,costs),unit,settings,a,b,t=st.session_state['simple_result']
    st.caption(f'Active run: {a} to {b} exclusive; trading from {t}; {unit}; starting capital {settings["capital"]:,.0f}.')
    tab1,tab2,tab3=st.tabs(['Results','Pair selection','Costs & export'])
    with tab1:
        for col,(_,row) in zip(st.columns(4),summary.iterrows()):
            col.metric(row.Strategy,display('Total return',row['Total return']),help=HELP['Total return'])
        st.dataframe(summary.style.format({'Total return':'{:.2%}','Annualised return':'{:.2%}','Annualised volatility':'{:.2%}','Max drawdown':'{:.2%}','Sharpe (zero RF)':'{:.2f}'},na_rep='N/A'),hide_index=True)
        st.line_chart(curves/settings['capital'])
        st.caption('SPY buy-and-hold is a frictionless directional reference, not a risk-matched benchmark. Negative results are retained. Historical 2021–2024 has already been inspected; this is exploratory research.')
    with tab2:
        st.dataframe(q,hide_index=True)
        st.dataframe(r,hide_index=True)
        st.caption('Validation ends before the trading quarter. Realised returns never enter the ranking for that quarter.')
    with tab3:
        st.dataframe(pd.DataFrame(costs.items(),columns=['Metric','Value']),hide_index=True)
        buf=io.BytesIO()
        with pd.ExcelWriter(buf,engine='xlsxwriter',engine_kwargs={'options':{'strings_to_formulas':False,'strings_to_urls':False}}) as w:
            for n,df in [('Performance',summary),('Quarterly',q),('Selection',r),('Daily ledger',l.reset_index()),('Equity curves',curves.reset_index()),('Costs',pd.DataFrame(costs.items(),columns=['Metric','Value']))]:
                df.to_excel(w,sheet_name=n,index=False)
        st.download_button('Download simple research Excel report',buf.getvalue(),'simple_research.xlsx','application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
