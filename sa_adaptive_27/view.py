"""Adaptive portfolio research interface; independent of legacy pair lab state."""
import io
from datetime import date
import numpy as np
import pandas as pd
import streamlit as st
from .engine import UNIVERSE,START,END,TEST_START,AdaptiveConfig,portfolio_backtest
from .data import fetch_prices
from sa_release_26.market_data import CATALOG,label
from sa_release_26.research_ui import HELP,display
from sa_release_26.engine import reference_metrics

@st.cache_data(ttl=1800,show_spinner=False,max_entries=4)
def prices(tickers,start,end):
    return fetch_prices(tickers,start,end)

@st.cache_data(show_spinner=False,max_entries=4)
def calculate(p,settings,test_start):
    return portfolio_backtest(p,AdaptiveConfig(**settings),test_start)

def render():
    st.subheader('Adaptive Statistical Arbitrage & Portfolio Optimisation')
    st.caption('Quarterly rolling selection • six models • fixed validation hurdles • no forward-result ranking')
    with st.sidebar:
        st.header('Adaptive portfolio settings')
        tickers=st.multiselect('Investment universe',sorted(CATALOG),default=list(UNIVERSE),format_func=lambda x:label(x,CATALOG),max_selections=50,key='adaptive_symbols')
        start=st.date_input('Data start',date.fromisoformat(START),min_value=date(1990,1,1),key='adaptive_start')
        end=st.date_input('End date (exclusive)',date.fromisoformat(END),min_value=date(1990,1,1),key='adaptive_end')
        test=st.date_input('First trading quarter',date.fromisoformat(TEST_START),min_value=date(1990,1,1),key='adaptive_test')
        capital=st.number_input('Portfolio starting capital',1000.,100000000.,100000.,1000.,key='adaptive_capital')
        fee=st.number_input('Fee per leg (bps)',0.,100.,5.,key='adaptive_fee')
        borrow=st.number_input('Annual short borrow (%)',0.,100.,2.,key='adaptive_borrow')
        gross=st.slider('Gross exposure multiple',.25,1.,1.,.25,key='adaptive_gross')
        slots=st.slider('Maximum pairs / capital sleeves',1,5,5,key='adaptive_slots')
        shortlist=st.slider('Pairs for model validation',4,12,8,key='adaptive_shortlist')
        run=st.button('Run adaptive portfolio',type='primary',key='adaptive_run',use_container_width=True)
    st.markdown('**Selection process:** screen correlations for every pair, test up to 24 for cointegration, then validate up to eight pairs by default using two parameter settings per model. The two-year formation and two-year validation windows roll quarterly.')
    st.caption('Qualification: positive net validation return in both chronological halves, Sharpe ≥ 0.5, maximum drawdown no worse than −20%, ≥5 completed trades and positive return under double costs. Rank by validation Sharpe; forbid shared tickers. Each qualifying sleeve gets 1 / maximum pairs of capital; spare sleeves remain in zero-yield cash. At each quarter-end liquidate and account for costs.')
    auto=st.session_state.pop('adaptive_auto',False)
    if run or auto:
        st.session_state.pop('adaptive_result',None)
        st.session_state.pop('adaptive_error',None)
        try:
            if len(tickers)<2 or not start<test<end: raise ValueError('Select at least two securities and valid chronological dates.')
            if not (test.month in (1,4,7,10) and test.day==1): raise ValueError('First trading date must be a calendar quarter start.')
            if pd.Timestamp(test)-pd.Timestamp(start)<pd.Timedelta(days=1460): raise ValueError('Allow at least four years before the first trading quarter.')
            # Limit interactive runtime while retaining all models and chronological selection.
            if (pd.Timestamp(end)-pd.Timestamp(test)).days>3653: raise ValueError('Limit trading history to ten years per run.')
            settings=dict(capital=capital,cost_bps=fee,borrow_pct=borrow,gross=gross,slots=slots,shortlist=shortlist)
            with st.spinner(f'Loading adjusted daily prices for {len(tickers)} securities...'):
                p,unit=prices(tuple(tickers),str(start),str(end))
            with st.spinner('Re-screening and validating models for each quarter; calculating net portfolio returns...'):
                result=calculate(p,settings,str(test))
            st.session_state['adaptive_result']=(result,unit,settings,tuple(tickers),str(start),str(end),str(test))
        except Exception as exc: st.session_state['adaptive_error']=str(exc)
    if 'adaptive_error' in st.session_state:
        st.error('Adaptive backtest could not complete: '+st.session_state['adaptive_error'])
    if 'adaptive_result' not in st.session_state:
        st.info('Run the preset or edit the sidebar and run research. No synthetic prices are substituted.')
        return
    (ledger,quarter,selected,m,refs),unit,settings,universe,a,b,t=st.session_state['adaptive_result']
    st.caption(f'Active run: {len(universe)} securities · {a} to {b} exclusive · final trading from {t} · {unit} · {len(quarter)} quarterly allocations')
    tabs=st.tabs(['Portfolio performance','Quarterly allocations','Selected strategies','Risk & diagnostics','Export'])
    with tabs[0]:
        for row in (['Total return','Annualised return','Sharpe (zero RF)','Max drawdown'],['Annualised volatility','Trades','Profitable quarters','Cash-only quarters']):
            for col,k in zip(st.columns(4),row):
                v=m[k]; val=f'{v:.2%}' if k=='Profitable quarters' else str(int(v)) if k=='Cash-only quarters' else display(k,v)
                col.metric(k,val,help=HELP.get(k,'Fraction of quarters with strictly positive returns.' if k=='Profitable quarters' else 'Quarters with no qualified pairs; capital remains in zero-yield cash.'))
        if m['Total return']<=0: st.warning('The adaptive rule did not generate a positive historical net return. No parameters or pairs were substituted after observing these results.')
        st.write(f'Net ending capital: {m["Final equity"]:,.2f} {unit}. Trading costs: {m["Trading costs"]:,.2f}; borrow costs: {m["Borrow costs"]:,.2f}.')
        st.line_chart(refs/settings['capital'])
        st.caption('Frictionless equal-weight buy-and-hold is a reference, not a risk-matched benchmark. Cash earns zero in this model.')
        st.line_chart((ledger.Equity/np.maximum.accumulate(np.r_[settings['capital'],ledger.Equity.to_numpy()])[1:]-1).rename('Drawdown'))
    with tabs[1]:
        st.bar_chart(quarter.set_index('Quarter')['Net return'])
        st.dataframe(quarter,hide_index=True,use_container_width=True)
        st.caption('Selection uses only information through Selection data end. Each block liquidates on its final observed close. Quarter boundary turnover and costs are included.')
    with tabs[2]:
        if selected.empty: st.info('No strategy passed all validation hurdles.')
        else:
            st.dataframe(selected,hide_index=True,use_container_width=True)
            st.bar_chart(selected.groupby('Model')['Realised P&L'].sum())
            st.caption('Realised results are reported after selection; they do not influence the earlier choice. Different models may be chosen at subsequent quarters.')
    with tabs[3]:
        st.line_chart(ledger['Gross exposure'])
        st.dataframe(pd.DataFrame([{'Portfolio':'Adaptive',**{k:m[k] for k in ['Total return','Annualised return','Sharpe (zero RF)','Max drawdown']}},*({'Portfolio':n,**reference_metrics(refs[n],settings['capital'])} for n in refs if n!='Adaptive portfolio')]),hide_index=True)
        st.markdown('**Limitations:** fixed contemporary universe (survivorship and selection bias); common trading dates; adjusted prices, constant borrow costs, no cash interest, market impact or margin calls. Correlation and cointegration screening are diagnostics, not guaranteed profit. Searching configurations raises overfitting risk even with chronological validation. The 2021–2024 period has been examined in earlier research; it is not pristine unseen evidence.')
    with tabs[4]:
        buf=io.BytesIO()
        with pd.ExcelWriter(buf,engine='xlsxwriter',engine_kwargs={'options':{'strings_to_formulas':False,'strings_to_urls':False}}) as w:
            for name,df in [('Performance',pd.DataFrame(m.items(),columns=['Metric','Value'])),('Settings',pd.DataFrame({**settings,'Data start':a,'Data end':b,'Test start':t,'Universe':', '.join(universe),'Currency':unit}.items(),columns=['Parameter','Value'])),('Quarterly',quarter),('Selected strategies',selected),('Daily ledger',ledger.reset_index()),('Benchmarks',refs.reset_index())]:
                df.to_excel(w,sheet_name=name,index=False); ws=w.sheets[name]; ws.freeze_panes(1,0); ws.set_column(0,max(0,len(df.columns)-1),23)
        st.download_button('Download adaptive portfolio Excel report',buf.getvalue(),'adaptive_portfolio.xlsx','application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
