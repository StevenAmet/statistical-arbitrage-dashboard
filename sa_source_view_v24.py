"""Streamlit display for publication-specific research."""
import streamlit as st
import pandas as pd
import numpy as np
from source_studies import (CHAN_START,CHAN_END,CHAN_BOOK,CHAN_COMPANION,GATEV_PAPER,GATEV_FIGURE,
                           read_chan_mat,read_price_csv,chan_example,gatev_figure)

def pct(v): return f'{v:.2%}' if np.isfinite(v) else 'N/A'

def render_original(which,download):
    if which=='chan':
        with st.sidebar:
            st.header('Original study settings')
            st.markdown('**EWA / EWC — Chan Example 3.3**')
            st.text_input('X / hedge ETF',value='EWA',disabled=True)
            st.text_input('Y / dependent ETF',value='EWC',disabled=True)
            st.date_input('Start',value=pd.Timestamp(CHAN_START).date(),disabled=True)
            st.date_input('Last trading date',value=pd.Timestamp('2012-04-09').date(),disabled=True)
            st.number_input('Delta',value=.0001,format='%.4f',disabled=True)
            st.number_input('Measurement variance',value=.001,format='%.3f',disabled=True)
            st.caption('Price levels, zero initial state/covariance; entry and exit at ±1 prediction SD; prior-close positions; no fee or borrowing deductions, no 60/40 split.')
            mode=st.radio('Original data / comparison',['Yahoo Finance adjusted prices','Author companion MAT file','Original-price CSV'])
            upload=st.file_uploader('Original companion file',type=['mat'] if mode=='Author companion MAT file' else ['csv']) if mode!='Yahoo Finance adjusted prices' else None
            refresh=st.button('Run original-method example',key='run_chan')
        st.subheader('Chan (2013) — Example 3.3 | Kalman Filter Mean Reversion')
        st.markdown(f'[Book]({CHAN_BOOK}) · [Publisher companion files]({CHAN_COMPANION})')
        st.caption('26 April 2006 – 9 April 2012. Published parameters were selected with hindsight. This is a historical illustration, not an independent holdout.')
        if mode!='Yahoo Finance adjusted prices' and upload is None:
            st.info('Upload your legitimately obtained companion MAT file (tday, syms, cl) or CSV with Date,EWA,EWC columns. Original files are not redistributed here.')
            return
        try:
            if mode=='Yahoo Finance adjusted prices':
                with st.spinner('Loading EWA and EWC over the original historical interval...'):
                    p,unit=download(('EWA','EWC'),CHAN_START,CHAN_END)
                st.info('Same historical period and published algorithm, but Yahoo adjusted-price vintage may differ from the original author data. Fixed measurement variance makes results sensitive to price scaling.')
            elif mode=='Author companion MAT file': p=read_chan_mat(upload)
            else: p=read_price_csv(upload,('EWA','EWC'),CHAN_START,CHAN_END)
            frame,m=chan_example(p)
            a,b,c=st.columns(3)
            a.metric('Calculated APR',pct(m['APR']),help='Compounded daily returns annualised with 252 trading sessions. Daily P&L is divided by prior gross invested notional, not fixed starting capital.')
            b.metric('Calculated Sharpe',f'{m["Sharpe"]:.2f}',help='Annualised daily return mean divided by sample standard deviation; zero risk-free rate.')
            c.metric('Maximum drawdown',pct(m['Max drawdown']))
            st.markdown('**Published reference:** APR 26.2%; Sharpe 2.4 (rounded).')
            st.caption(f'Observed data: {frame.index[0]:%Y-%m-%d} to {frame.index[-1]:%Y-%m-%d}; {len(frame)} sessions. A numerical match requires the same original price vintage and complete observations.')
            st.line_chart(frame[['Growth']])
            st.line_chart(frame[['Z']].assign(Upper=1.,Lower=-1.))
            st.line_chart(frame[['Hedge shares','Intercept']])
            st.dataframe(frame.tail(15))
            st.download_button('Download calculated original-method series',frame.to_csv(),'chan_example_3_3.csv')
        except Exception as exc: st.error(f'Original-method calculation could not complete: {exc}')
    else:
        with st.sidebar:
            st.header('Original study settings')
            st.markdown('**Kennecott / Uniroyal — Gatev et al., Figure 1**')
            dates=st.radio('Source date interpretation',['Figure caption: Aug 1963–Jan 1964','Body text: Aug 1962–Jan 1963'])
            start,end=('1963-08-01','1964-02-01') if dates.startswith('Figure') else ('1962-08-01','1963-02-01')
            st.caption(f'Formation starts {(pd.Timestamp(start)-pd.DateOffset(years=1)):%Y-%m-%d}; trading ends {(pd.Timestamp(end)-pd.Timedelta(days=1)):%Y-%m-%d}.')
            delay=st.radio('Execution convention',[0,1],format_func=lambda x:'Same close (paper baseline)' if x==0 else 'One session later (sensitivity)')
            upload=st.file_uploader('Original CRSP total-return price CSV',type=['csv'],key='gatev_original_data')
        st.subheader('Gatev, Goetzmann & Rouwenhorst (2006) — Figure 1')
        st.markdown(f'[Published paper]({GATEV_PAPER}) · [Original figure]({GATEV_FIGURE})')
        st.warning('The paper body says August 1962, but the Figure 1 caption says August 1963–January 1964. The caption is the default; both interpretations are exposed. These historical companies are not represented by modern KO/PEP tickers.')
        st.markdown('**Published illustration:** pair 5, five openings in six months; first opening on trading day 7, first close on day 36. The paper studies US daily CRSP data over 1962–2002, with rolling 12-month formation and six-month trading periods; this panel concerns the single illustrated pair, not the full portfolio.')
        st.caption('Use dividend-reinvested price levels; enter beyond 2 formation standard deviations, close when paths cross or at period end, one dollar per leg at entry. No stop loss, 40-day limit, or daily rebalancing.')
        if upload is None:
            st.info('Original-data replication requires historical Kennecott and Uniroyal CRSP data. Upload a licensed CSV with Date,Kennecott,Uniroyal columns covering formation and trading. No modern price proxy or fabricated result is used.')
            return
        try:
            formation=(pd.Timestamp(start)-pd.DateOffset(years=1)).date().isoformat()
            p=read_price_csv(upload,('Kennecott','Uniroyal'),formation,end)
            l,t,sd=gatev_figure(p,start,end,delay)
            a,b=st.columns(2); a.metric('Calculated closed trades',len(t)); b.metric('P&L per $1 long committed',f'{l.iloc[-1]["Cumulative P&L per $1 long"]:.4f}')
            st.caption(f'Formation gap SD: {sd:.5f}; observed trading sessions: {len(l)}. Numerical comparison depends on data provenance and date interpretation.')
            st.line_chart(l[['Kennecott normalised','Uniroyal normalised']])
            st.line_chart(l[['Open','Cumulative P&L per $1 long']])
            st.dataframe(t)
            st.download_button('Download calculated daily series',l.to_csv(),'gatev_figure_1.csv')
        except Exception as exc: st.error(f'Original figure calculation could not complete: {exc}')
