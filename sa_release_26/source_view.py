"""Streamlit display for publication-specific research."""
import streamlit as st
import pandas as pd
import numpy as np
from .source_studies import (CHAN_START,CHAN_END,CHAN_BOOK,CHAN_COMPANION,GATEV_PAPER,GATEV_FIGURE,
                           read_chan_mat,read_price_csv,chan_example,gatev_figure,chan_replication_check,CHAN_REFERENCE_APR,CHAN_REFERENCE_SHARPE)
from .market_data import fetch_prices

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
            mode=st.radio('Original data / comparison',['Yahoo Finance adjusted prices','Yahoo Finance unadjusted close','Author companion MAT file','Original-price CSV'])
            upload=st.file_uploader('Original companion file',type=['mat'] if mode=='Author companion MAT file' else ['csv']) if mode in ('Author companion MAT file','Original-price CSV') else None
            refresh=st.button('Run original-method example',key='run_chan')
        st.subheader('Chan (2013) — Example 3.3 | Kalman Filter Mean Reversion')
        st.markdown(f'[Book]({CHAN_BOOK}) · [Publisher companion files]({CHAN_COMPANION})')
        st.caption('26 April 2006 – 9 April 2012. Published parameters were selected with hindsight. This is a historical illustration, not an independent holdout.')
        if mode in ('Author companion MAT file','Original-price CSV') and upload is None:
            st.info('Upload your legitimately obtained companion MAT file (tday, syms, cl) or CSV with Date,EWA,EWC columns. Original files are not redistributed here.')
            return
        try:
            if mode=='Yahoo Finance adjusted prices':
                with st.spinner('Loading EWA and EWC over the original historical interval...'):
                    p,unit=download(('EWA','EWC'),CHAN_START,CHAN_END)
                st.info('Same historical period and published algorithm, but Yahoo adjusted-price vintage may differ from the original author data. Fixed measurement variance makes results sensitive to price scaling.')
            elif mode=='Yahoo Finance unadjusted close':
                with st.spinner('Loading Yahoo close prices without dividend adjustments...'):
                    p,unit=fetch_prices(('EWA','EWC'),CHAN_START,CHAN_END,adjusted=False)
                st.info('Unadjusted Close is another data convention, not a verified match to the original companion file.')
            elif mode=='Author companion MAT file': p=read_chan_mat(upload)
            else: p=read_price_csv(upload,('EWA','EWC'),CHAN_START,CHAN_END)
            frame,m=chan_example(p)
            a,b,c=st.columns(3)
            a.metric('Calculated APR',pct(m['APR']),help='Compounded daily returns annualised with 252 trading sessions. Daily P&L is divided by prior gross invested notional, not fixed starting capital.')
            b.metric('Calculated Sharpe',f'{m["Sharpe"]:.2f}',help='Annualised daily return mean divided by sample standard deviation; zero risk-free rate.')
            c.metric('Maximum drawdown',pct(m['Max drawdown']))
            check=chan_replication_check(p,m)
            st.markdown('**Published reference:** APR 26.2%; Sharpe 2.4 (rounded). The companion MATLAB script prints 26.2252% and 2.361162.')
            st.dataframe(pd.DataFrame({'Metric':['APR','Sharpe'],'Calculated':[m['APR'],m['Sharpe']],'Reference':[CHAN_REFERENCE_APR,CHAN_REFERENCE_SHARPE],'Difference':[m['APR']-CHAN_REFERENCE_APR,m['Sharpe']-CHAN_REFERENCE_SHARPE]}),hide_index=True)
            st.caption(f'APR difference: {check["apr_gap_pp"]:+.3f} percentage points. Sharpe difference: {check["sharpe_gap"]:+.4f}. Input SHA-256: {check["sha256"]}.')
            if check['matches_printed_reference']:
                st.success('Numerical match to the printed script reference within rounding tolerance. Verify original dataset provenance separately.')
            else:
                st.warning('Not an exact numerical match. The equations use fixed price-level noise: dividend adjustments, vintage, scaling or observations may differ. No parameters have been fitted to force the published result.')
            if not check['complete_window']: st.warning('The original historical dates or 1,500-session reference count are incomplete.')
            if st.button('Compare Yahoo adjusted and unadjusted prices',key='chan_compare_data'):
                rows=[]
                for adjust in (True,False):
                    try:
                        q,_=download(('EWA','EWC'),CHAN_START,CHAN_END) if adjust else fetch_prices(('EWA','EWC'),CHAN_START,CHAN_END,adjusted=False)
                        _,mm=chan_example(q); cc=chan_replication_check(q,mm)
                        rows.append({'Price convention':'Adjusted' if adjust else 'Unadjusted close','APR':mm['APR'],'Sharpe':mm['Sharpe'],'Sessions':len(q),'APR gap (pp)':cc['apr_gap_pp']})
                    except Exception as exc: rows.append({'Price convention':'Adjusted' if adjust else 'Unadjusted close','Error':str(exc)})
                st.dataframe(pd.DataFrame(rows),hide_index=True)
            st.caption('To verify the published result, use the original inputData_ETF.mat obtained from the publisher or author. We have not obtained or redistributed it.')
            st.caption(f'Observed data: {frame.index[0]:%Y-%m-%d} to {frame.index[-1]:%Y-%m-%d}; {len(frame)} sessions. A numerical match requires the same original price vintage and complete observations.')
            st.line_chart(frame[['Growth']])
            st.line_chart(frame[['Z']].assign(Upper=1.,Lower=-1.))
            st.line_chart(frame[['Hedge shares','Intercept']])
            st.dataframe(frame.tail(15))
            st.download_button('Download calculated original-method series',frame.to_csv(),'chan_example_3_3.csv')
        except Exception as exc: st.error(f'Original-method calculation could not complete: {exc}')
