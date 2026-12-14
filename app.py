import io
from dataclasses import asdict
from datetime import date, timedelta
import logging
import sys
from pathlib import Path
import streamlit as st

st.set_page_config(page_title='Statistical Arbitrage & Algorithmic Trading',layout='wide')
# Isolated release package prevents old, identically named modules from
# being reused after Streamlit Community Cloud hot reloads.
ROOT=Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0,str(ROOT))
try:
    import numpy as np
    import pandas as pd
    from sa_release_26.presets import EXAMPLES, DISCOVERY
    from sa_adaptive_27.view import render as render_adaptive
    from sa_simple_28.view import render as render_simple
    from sa_release_26.source_view import render_original
    from sa_release_26.discovery import discover, criteria_text
    from sa_release_26.market_data import CATALOG, label, normalize_symbols, search_quotes, fetch_prices
    from sa_release_26.engine import Config, METHODS, backtest, metrics, scan, demo, benchmark_curves, reference_metrics, walk_forward, cost_stress, ranked_cointegration, history_sensitivity, relationship_assessment
    from sa_release_26.research_ui import HELP, PCT, display, interpretation, BOOK, PAPER, STYLE
except ImportError as exc:
    logging.getLogger(__name__).exception('Release 2.8 startup import failed')
    st.error('Release 2.8 could not initialise a required Python module.')
    st.caption('Open Manage app → Reboot app to reload the deployment. If the issue persists, check the Streamlit logs for the startup import failure.')
    st.code(f'Import category: {type(exc).__name__}; module: {exc.name or "not specified"}')
    st.stop()

if st.session_state.get('_sa_release')!='2.8':
    for _key in ('research','research_error','history_result','queued_example','active_example','original_study','scanner_pair','scanner_rank','adaptive_mode','adaptive_result','adaptive_error','adaptive_auto','simple_mode','simple_auto','simple_result','simple_error'):
        st.session_state.pop(_key,None)
    st.session_state['_sa_release']='2.8'
st.markdown(STYLE,unsafe_allow_html=True)
st.markdown('<style>' + (Path(__file__).resolve().parent / '.streamlit' / 'report.css').read_text(encoding='utf-8') + '</style>', unsafe_allow_html=True)
st.markdown('<div class="quant-header"><div class="quant-kicker">QUANTITATIVE RESEARCH / SYSTEMATIC STRATEGIES / V2.8</div><div class="quant-title">Statistical Arbitrage &amp; Algorithmic Trading</div><div class="quant-sub">Relative value · Portfolio analytics · Execution simulation · Steven Amet</div></div>',unsafe_allow_html=True)
with st.expander('Research origins & academic references',expanded=False):
    st.markdown(f'**Original inspiration:** Ernest P. Chan (2013), [Algorithmic Trading: Winning Strategies and Their Rationale]({BOOK}), Wiley. The book discusses mean reversion, statistical arbitrage and dynamic regression using a Kalman filter. This dashboard is an independent log-price implementation, not a reproduction of the book’s MATLAB backtest.')
    st.markdown(f'**New strategy:** Evan Gatev, William N. Goetzmann and K. Geert Rouwenhorst (2006), [Pairs Trading: Performance of a Relative-Value Arbitrage Rule]({PAPER}), Review of Financial Studies 19(3), 797–827. The distance approach matches historical normalised price paths. Our adaptation uses the selected formation period, a frozen gap standard deviation, equal-dollar legs, configurable thresholds and explicit costs; it does not replicate the paper’s portfolio construction or reported returns.')
st.info('Research only. Simulated long/short strategies, not live trading or investment recommendations. Synthetic demo data is explicitly labelled.')

@st.cache_data(ttl=1800,show_spinner=False)
def download(tickers,start,end):
    return fetch_prices(tickers,start,end)

@st.cache_data(ttl=3600,show_spinner=False)
def lookup(query):
    return search_quotes(query)

def symbol_picker(mode):
    st.markdown('#### Securities')
    st.caption('Type a company name or ticker in the dropdown and select the matching listing.')
    directory={**CATALOG,**st.session_state.get('extra_symbols',{})}
    key='symbols_scanner' if mode=='Pair Scanner' else 'symbols_lab'
    defaults=['META','NVDA'] if mode=='Pair Scanner' else ['EWA','EWC']
    # Preserve selection when lookup results change.
    existing=st.session_state.get(key,defaults)
    for symbol in existing:
        directory.setdefault(symbol,symbol)
    with st.expander('Find more listings / enter exact ticker'):
        query=st.text_input('Search Yahoo by company or ticker',key='lookup_query',placeholder='e.g. Nintendo, LVMH')
        if st.button('Find listings',key='find_listings'):
            if not query.strip():
                st.warning('Enter a company name or ticker.')
            else:
                try:
                    with st.spinner('Searching Yahoo Finance...'): found=lookup(query.strip())
                    if found:
                        st.session_state['extra_symbols']={**st.session_state.get('extra_symbols',{}),**found}
                        directory.update(found)
                        st.success(f'{len(found)} matching listings added to the selector below.')
                    else: st.info('No matches. Try a more specific company name or exact ticker.')
                except Exception as exc: st.warning(str(exc))
        exact=st.text_input('Exact ticker not listed (optional)',key='exact_symbols',placeholder='e.g. 7203.T, VUSA.L')
        if st.button('Add exact ticker to list',key='add_exact'):
            try:
                new=normalize_symbols(exact.split(','))
                if not new: raise ValueError('Enter an exact ticker.')
                additions={s:directory.get(s,'Custom symbol') for s in new}
                st.session_state['extra_symbols']={**st.session_state.get('extra_symbols',{}),**additions}
                directory.update(additions)
                st.success('Added to the selector below. Select the required listing.')
            except ValueError as exc: st.warning(str(exc))
    # Options are stable symbols; displayed labels contain ticker and company name.
    selected=st.multiselect('Ticker or company name',sorted(directory),default=defaults if key not in st.session_state else None,
                            format_func=lambda s:label(s,directory),key=key,
                            max_selections=20 if mode=='Pair Scanner' else 2,
                            placeholder='Type Apple, AP, NVIDIA, NVDA…',
                            help='Select two instruments for Pairs Trading Lab or 2–20 for Pair Scanner. Type to filter the built-in list; use Find more listings for additional markets.')
    if mode=='Pair Scanner':
        n=len(selected); st.caption(f'{n} securities selected · {n*(n-1)//2} candidate pairs')
    return selected


def report(pair, c, m, d, cut):
    p=d['Engle-Granger p-value']; h=d['Half-life (sessions)']; sharpe=m['Sharpe (zero RF)']; total=m['Total return']; dd=m['Max drawdown']
    return (f'{pair}: {c.method}. The training-only Engle–Granger p-value is {p:.4f}, '+
            ('below' if p<.05 else 'not below')+' the conventional 5% threshold. This is evidence about the fitted relationship, not a guarantee of persistence. '+
            f'Estimated training half-life: {h:.1f} common sessions (NaN means a valid stationary AR(1) half-life was not estimated). '+
            f'The holdout starts {cut:%Y-%m-%d}. After modeled costs the total return is {total:.2%}, Sharpe {sharpe:.2f} and maximum drawdown {dd:.2%}. '+
            f'{m["Trades"]} closed round trips were recorded; fees {m["Trading costs"]:,.2f}, borrow {m["Borrow costs"]:,.2f}. '+
            'A positive return is not proof of robustness. Test a new untouched time period and higher friction before drawing conclusions. Repeated holdout tuning invalidates its status as unseen data.')


def excel_bytes(p, c, ledger, sig, trades, m, d, narrative, comparisons, unit, source, ref_table, stress, folds):
    buf=io.BytesIO()
    with pd.ExcelWriter(buf,engine='xlsxwriter',engine_kwargs={'options':{'strings_to_formulas':False,'strings_to_urls':False}}) as w:
        sheets={'Research summary':pd.DataFrame({'Research notes':[narrative],'Capital unit':[unit],'Data source':[source]}),
                'Settings':pd.DataFrame(asdict(c).items(),columns=['Parameter','Value']),
                'Performance':pd.DataFrame(m.items(),columns=['Metric','Value']),
                'Training diagnostics':pd.DataFrame(d.items(),columns=['Metric','Value']),
                'Model comparison':comparisons,'Benchmarks':ref_table,'Cost stress':stress,'Walk forward':folds,'Metric guide':pd.DataFrame(HELP.items(),columns=['Metric','Interpretation']),'Daily ledger':ledger.reset_index(),'Signals':sig.reset_index(),'Prices':p.reset_index(),'Trades':trades}
        for name,df in sheets.items():
            df.to_excel(w,sheet_name=name,index=False); ws=w.sheets[name]; ws.freeze_panes(1,0); ws.autofilter(0,0,len(df),len(df.columns)-1)
            ws.set_column(0,len(df.columns)-1,23)
            if name=='Research summary':
                ws.set_column(0,0,105,w.book.add_format({'text_wrap':True,'valign':'top'})); ws.set_row(1,145)
            if name=='Performance':
                ws.set_column(0,0,31); pct=w.book.add_format({'num_format':'0.00%'}); num=w.book.add_format({'num_format':'0.00'})
                for i,(k,v) in enumerate(m.items(),1):
                    if np.isfinite(v): ws.write_number(i,1,v,pct if k in PCT else num)
    return buf.getvalue()

def apply_example(example):
    st.session_state.pop('simple_mode',None)
    st.session_state.pop('adaptive_mode',None)
    st.session_state.pop('original_study',None)
    settings=example.widget_values()
    if example.id=='discovery':
        settings.pop('symbols_lab',None)
        settings.update(research_mode='Pair Scanner',symbols_scanner=list(example.tickers),profit_screen=True)
        st.session_state.pop('scanner_pair',None)
    if example.id!='discovery': settings['profit_screen']=False
    for key,value in settings.items():
        st.session_state[key]=value
    st.session_state['queued_example']=example.id
    st.session_state['active_example']=example.id

st.markdown('### One-click research examples')
st.caption('Select a modern example to populate the sidebar and run a backtest, or select an original publication study to inspect its fixed methodology and data requirements.')
def select_original(which):
    st.session_state.pop('simple_mode',None)
    st.session_state.pop('adaptive_mode',None)
    st.session_state['original_study']=which

def exit_original():
    st.session_state.pop('original_study',None)

for col,example in zip(st.columns(4),EXAMPLES):
    if example.id=='chan':
        title='03 | Chan: original Example 3.3'
        col.button(title,key='original_'+example.id,on_click=select_original,args=(example.id,),use_container_width=True)
        col.caption('Original publication methodology')
    else:
        col.button(example.title,key='example_'+example.id,on_click=apply_example,args=(example,),use_container_width=True,help=example.rationale)
        col.caption(example.method)
with st.expander('Chan: modern risk-managed adaptation'):
    example=EXAMPLES[2]
    st.button(example.title+' (adaptation)',key='example_'+example.id,on_click=apply_example,args=(example,),use_container_width=True)
    st.caption('The modern adaptation retains a 60/40 holdout, fees and risk controls. Example 04 uses accessible KO/PEP data and the Gatev-inspired distance method, not a reconstruction of Figure 1.')
st.button(DISCOVERY.title,key='example_discovery',on_click=apply_example,args=(DISCOVERY,),use_container_width=True,help=DISCOVERY.rationale)
st.caption('20 equities · 190 candidate pairs · 2015–2024 · statistical screening + net-return validation + locked final test')
def select_adaptive():
    st.session_state.pop('simple_mode',None)
    st.session_state.pop('original_study',None)
    st.session_state['adaptive_mode']=True
    st.session_state['adaptive_auto']=True
    from sa_adaptive_27.engine import UNIVERSE,START,END,TEST_START
    st.session_state.update(adaptive_symbols=list(UNIVERSE),adaptive_start=date.fromisoformat(START),
                            adaptive_end=date.fromisoformat(END),adaptive_test=date.fromisoformat(TEST_START),
                            adaptive_capital=100000.,adaptive_fee=5.,adaptive_borrow=2.,adaptive_gross=1.,
                            adaptive_slots=5,adaptive_shortlist=8)

def exit_adaptive():
    st.session_state.pop('adaptive_mode',None)

def select_simple():
    st.session_state.pop('adaptive_mode',None)
    st.session_state.pop('original_study',None)
    st.session_state['simple_mode']=True
    st.session_state['simple_auto']=True
    from sa_simple_28.engine import START,END,TEST_START
    st.session_state.update(simple_start=date.fromisoformat(START),simple_end=date.fromisoformat(END),
                            simple_test=date.fromisoformat(TEST_START),simple_capital=100000.,simple_fee=5.,simple_borrow=2.)

def exit_simple():
    st.session_state.pop('simple_mode',None)

st.button('06 | Simple systematic research',key='example_simple',on_click=select_simple,use_container_width=True)
st.caption('Six economically related pairs · fixed trading rule · SPY trend comparison')
st.markdown('[Simple research results](https://github.com/StevenAmet/statistical-arbitrage-dashboard/blob/main/examples/SIMPLE.md)')
with st.expander('Advanced research — previous adaptive optimiser'):
    st.button('Adaptive Statistical Arbitrage & Portfolio Optimisation',key='example_adaptive',on_click=select_adaptive,use_container_width=True)
    st.markdown('[Previous adaptive results and methodology](https://github.com/StevenAmet/statistical-arbitrage-dashboard/blob/main/examples/ADAPTIVE.md)')
with st.expander('Example methodology and historical windows'):
    for example in (*EXAMPLES,DISCOVERY):
        st.markdown(f'**{example.title}** · {example.start} to {example.end} (exclusive) · {example.method}. {example.rationale}')
    st.caption('The five modern adaptations/discovery presets use USD-listed securities, 100,000 starting capital, 60% formation / 40% holdout, gross exposure 1×, 5 bps trading cost per leg, 2% annual short borrow, next-close execution and 40-session maximum holding. Chan uses 1σ entry / zero exit; the others use 2σ / 0.25σ. These are our independent configurations.')
    st.markdown('[GitHub: worked example results and interpretations](https://github.com/StevenAmet/statistical-arbitrage-dashboard/blob/main/examples/RESULTS.md)')

if st.session_state.get('simple_mode'):
    st.button('Return to custom research',key='exit_simple',on_click=exit_simple)
    render_simple()
    st.stop()

if st.session_state.get('adaptive_mode'):
    st.button('Return to custom research',key='exit_adaptive',on_click=exit_adaptive)
    render_adaptive()
    st.stop()

if st.session_state.get('original_study') not in (None,'chan'):
    st.session_state.pop('original_study',None)
if st.session_state.get('original_study'):
    st.button('Return to custom research',key='exit_original',on_click=exit_original)
    render_original(st.session_state['original_study'],download)
    st.stop()

with st.sidebar:
    st.header('Research settings')
    mode=st.radio('Mode',['Pairs Trading Lab','Pair Scanner'],key='research_mode')
    source=st.radio('Data source',['Synthetic demo','Yahoo Finance','CSV upload'],key='data_source')
    upload=None; tickers=[]; confirmed=True
    if source=='Yahoo Finance':
        tickers=symbol_picker(mode)
        start=st.date_input('Start date',date.today()-timedelta(days=365*5),min_value=date(1990,1,1),max_value=date.today()+timedelta(days=1),key='start_date'); end=st.date_input('End date (exclusive)',date.today(),min_value=date(1990,1,1),max_value=date.today()+timedelta(days=1),key='end_date')
    elif source=='CSV upload':
        upload=st.file_uploader('CSV: Date column plus one column per ticker',type=['csv']); confirmed=st.checkbox('Prices share the same currency and are split/dividend adjusted'); unit=st.text_input('Capital currency / unit','EUR')
    method=st.selectbox('Model',METHODS,key='model',help='Kalman: dynamic regression. OLS: fixed or rolling regression. Bollinger: log ratio. OU: AR(1) mean reversion. Gatev: normalised price distance with equal-dollar legs.'); window=st.slider('Calibration / rolling window',20,180,60,10,key='lookback',help='Initial Kalman and rolling lookback. Fixed OLS and distance formation use the full training sample.')
    entry=st.slider('Entry |Z|',.5,4.,2.,.25,key='entry_z'); exit_=st.slider('Exit |Z|',0.,1.5,.25,.25,key='exit_z'); stop=st.slider('Stop |Z|',2.5,8.,4.,.25,key='stop_z')
    delta=st.select_slider('Kalman adaptation (delta)',options=[.00001,.0001,.001,.01,.05],value=.0001,key='kalman_delta')
    capital=st.number_input('Starting capital (quote currency units)',1000.,100000000.,100000.,1000.,key='initial_capital')
    gross=st.slider('Gross exposure multiple',.25,2.,1.,.25,key='gross_exposure'); fees=st.number_input('Trading cost (bps per leg notional)',0.,100.,5.,key='fee_bps'); borrow=st.number_input('Annual short borrow cost (%)',0.,100.,2.,key='borrow_rate')
    train=st.slider('Training fraction',.4,.8,.6,.05,key='training_fraction'); max_hold=st.slider('Maximum holding sessions',5,120,40,key='max_holding')
    profit_screen=st.checkbox('Profitability-aware selection',value=False,key='profit_screen',help=criteria_text()) if mode=='Pair Scanner' else False
    compare=st.checkbox('Compare all six models on same holdout',True,key='compare_models')
    run=st.button('Run research',type='primary',key='run_research',use_container_width=True)

queued=st.session_state.pop('queued_example',None)
if run or queued:
    if run and not queued: st.session_state.pop('active_example',None)
    st.session_state.pop('research',None)
    st.session_state.pop('research_error',None)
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
            if mode=='Pairs Trading Lab' and len(tickers)!=2: raise ValueError('Select exactly two securities in the ticker dropdown.')
            if not 2<=len(tickers)<=20: raise ValueError('Select 2–20 securities in the ticker dropdown.')
            if start>=end: raise ValueError('End date must be after start date.')
            with st.spinner(f'Retrieving adjusted daily prices for {", ".join(tickers)} from Yahoo Finance...'):
                p,unit=download(tuple(tickers),str(start),str(end))
        if not 2<=p.shape[1]<=20: raise ValueError('Provide 2–20 series.')
        if len(p)<100: raise ValueError(f'Only {len(p)} common valid daily observations. Choose a longer date range (at least 100 sessions).')
        training=int(len(p)*c.train_fraction)
        if training<c.window+20 or len(p)-training<30: raise ValueError(f'{len(p)} common sessions leave too little training or test data for the chosen lookback. Extend the date range or reduce the lookback.')
        if mode=='Pair Scanner' and training<80: raise ValueError('Pair Scanner requires at least 80 common training dates. Extend the date range or increase the training fraction.')
        if mode=='Pairs Trading Lab' and p.shape[1]!=2: raise ValueError('Pairs Lab requires exactly two tickers or CSV columns.')
        st.session_state['research']=(p,c,unit,source,mode,compare,profit_screen)
        st.session_state.pop('history_result',None)
        st.session_state.pop('scanner_pair',None)
        st.session_state.pop('scanner_rank',None)
    except Exception as e:
        st.session_state['research_error']=str(e)

if 'research_error' in st.session_state:
    st.error('Research could not run: '+st.session_state['research_error'])
    st.caption('No synthetic or substitute prices have been used. Correct the settings or retry, then press Run research again.')
    st.stop()
if 'research' not in st.session_state:
    st.markdown('### Start with the synthetic demo\nRun research from the sidebar, or enter two real tickers. The demo is deliberately generated with a mean-reverting relationship and is not evidence of live performance.')
    st.stop()
saved=st.session_state['research']
p,c,unit,source,mode,compare=saved[:6]
profit_screen=saved[6] if len(saved)>6 else False
if st.session_state.get('active_example'):
    chosen=next((x for x in (*EXAMPLES,DISCOVERY) if x.id==st.session_state['active_example']),None)
    if chosen:
        st.markdown(f'**Research example: {chosen.title}**')
        st.caption(chosen.rationale)
st.success(f'Data ready: {", ".join(p.columns)} · {len(p):,} common sessions · {unit}')
st.caption(f'Active run: {source} | {mode} | {c.method} | {p.index.min():%Y-%m-%d} to {p.index.max():%Y-%m-%d}. Change settings and click Run research to refresh.')
@st.cache_data(show_spinner=False,max_entries=8)
def cached_scan(p,train_fraction):
    return ranked_cointegration(scan(p,train_fraction))

@st.cache_data(show_spinner=False,max_entries=6)
def cached_discovery(p,config_values):
    return discover(p,Config(**config_values))

try:
    selected_adjusted=None
    if mode=='Pair Scanner' and profit_screen:
        st.subheader('Profitability-aware quantitative discovery')
        st.caption(criteria_text())
        with st.spinner('Screening formation data and testing candidate profitability on validation data...'):
            ranking,pair,form,end=cached_discovery(p,asdict(c))
        st.caption(f'Formation: {p.index[0]:%Y-%m-%d} to {p.index[form-1]:%Y-%m-%d} | Validation: {p.index[form]:%Y-%m-%d} to {p.index[end-1]:%Y-%m-%d} | Final test: {p.index[end]:%Y-%m-%d} to {p.index[-1]:%Y-%m-%d}.')
        for col,k,v in zip(st.columns(4),['Pairs tested','Validated','Passed hurdles','Adjusted p < 0.05'],[len(ranking),int(ranking.Shortlisted.sum()),int(ranking.Eligible.sum()),int((ranking['Adjusted p-value (BY)']<.05).sum())]): col.metric(k,v)
        cols=['X','Y','Engle-Granger p-value','Adjusted p-value (BY)','Validation return','Validation Sharpe','Validation drawdown','Validation trades','Double-cost return','Screen status']
        st.dataframe(ranking[cols].style.format({k:'{:.2%}' for k in ['Validation return','Validation drawdown','Double-cost return']},na_rep='N/A'),hide_index=True,use_container_width=True)
        st.download_button('Download validation rankings',ranking.to_csv(index=False),'validation_rankings.csv','text/csv')
        if pair is None:
            st.warning('No candidate meets the pre-set profitability and risk hurdles. The research rule stays in cash; no final-test winner is cherry-picked.')
            st.metric('Rule allocation to cash','100%',help='No validated pair. Modelled zero-yield cash; no claim of investment suitability.')
            st.stop()
        selected=ranking.iloc[0]; selected_adjusted=float(selected['Adjusted p-value (BY)'])
        st.success(f'Locked candidate: {pair[0]} / {pair[1]} | validation net return {selected["Validation return"]:.2%} | validation Sharpe {selected["Validation Sharpe"]:.2f}.')
        st.caption('The final evaluation below can be negative even though validation passed. Do not select a different pair after seeing the final result. The universe is selected with present-day knowledge.')
        p=p[list(pair)]
    elif mode=='Pair Scanner':
        st.subheader('Training-only pair discovery')
        with st.spinner('Calculating training-only pair statistics...'):
            ranking=cached_scan(p,c.train_fraction)
        raw=int((ranking['Engle-Granger p-value']<.05).sum()); adjusted=int((ranking['Adjusted p-value (BY)']<.05).sum())
        for col,k,v,h in zip(st.columns(3),['Pairs tested','Raw p < 0.05','Adjusted p < 0.05'],[len(ranking),raw,adjusted],['All unordered pairs on common training dates.','Unadjusted screening may produce false positives when many pairs are tested.','Benjamini–Yekutieli correction accounts for dependent tests.']):
            col.metric(k,v,help=h)
        if adjusted==0:
            st.warning('No candidate passes the 5% multiple-testing-adjusted threshold. The top-ranked pair is exploratory, not statistically confirmed.')
        else:
            st.success(f'{adjusted} candidate(s) pass the 5% adjusted threshold on training data. This does not guarantee future convergence.')
        rank_by=st.selectbox('Rank pairs by',['Adjusted p-value (BY)','Engle-Granger p-value','Normalised price distance (MSE)'],key='scanner_rank',help='BY-adjusted ranking uses formation data only and accounts for dependent tests. Distance uses historical normalised prices.')
        if rank_by in ranking and rank_by!='Adjusted p-value (BY)': ranking=ranking.sort_values(rank_by,na_position='last',kind='stable').reset_index(drop=True)
        st.dataframe(ranking,use_container_width=True,hide_index=True)
        st.download_button('Download scanner results',ranking.to_csv(index=False),'pair_scan.csv','text/csv')
        st.caption('Ranked using training data only; BY correction adjusts cointegration p-values for dependent multiple tests. No holdout returns enter the ranking. Repeatedly examining holdout pairs may introduce selection bias.')
        choices=list(zip(ranking.X,ranking.Y))
        if not choices: raise ValueError('No candidate pairs could be evaluated.')
        if len(choices)==1:
            pair=choices[0]; st.info(f'One candidate pair: {pair[0]} / {pair[1]}. Running its holdout backtest automatically.')
        else:
            pair=st.selectbox('Choose pair for holdout evaluation',choices,format_func=lambda x:f'{x[0]} / {x[1]}',key='scanner_pair')
        selected_adjusted=float(ranking.loc[(ranking.X==pair[0])&(ranking.Y==pair[1]),'Adjusted p-value (BY)'].iloc[0])
        st.caption(f'Selected {pair[0]} / {pair[1]} | adjusted training p-value {selected_adjusted:.5f}. The initial selection is based on the training rank, not holdout profit.')
        p=p[list(pair)]
    with st.spinner(f'Running {c.method} backtest for {" / ".join(p.columns)}...'):
        ledger,sig,trades,d,cut=backtest(p,c)
        m=metrics(ledger,trades,c.capital)
    pair=' / '.join(p.columns)
    st.subheader(pair+' — holdout results')
    st.markdown('#### Statistical relationship assessment')
    status,relevance=relationship_assessment(d,c.method)
    for col,k in zip(st.columns(3),['Engle-Granger p-value','Correlation (daily returns)','Half-life (sessions)']):
        col.metric(k,display(k,d[k]),help=HELP[k])
    st.markdown(f'**Training evidence:** {status}.')
    st.caption('The null hypothesis is no cointegration. Failure to reject is not proof of no relationship; a small p-value is not a probability of profitable trading. Half-life is descriptive, not proof of stationarity.')
    st.info(relevance)
    if selected_adjusted is not None:
        st.caption(f'Multiple-testing adjusted p-value for this scanner pair: {selected_adjusted:.5f}. '+('Based on initial formation only; assessment above uses the full pre-holdout training period.' if profit_screen else ''))

    if not len(trades):
        st.info('Backtest completed with zero closed trades. The model found no qualifying executed entries under these settings. Flat equity and undefined risk ratios are valid results, not a missing simulation.')
    refs=benchmark_curves(p,cut,c.capital)
    ref_stats={name:reference_metrics(refs[name],c.capital) for name in refs}
    ref_keys=['Total return','Annualised return','Annualised volatility','Sharpe (zero RF)','Max drawdown']
    ref_table=pd.DataFrame([{'Portfolio':'Strategy',**{k:m[k] for k in ref_keys}},*({'Portfolio':name,**v} for name,v in ref_stats.items())])
    tabs=st.tabs(['Executive summary','Signals & hedge ratio','Model comparison','Diagnostics & learning','Trade ledger / export','Robustness & benchmarks','History sensitivity'])
    narrative=report(pair,c,m,d,cut)+' '+interpretation(m,ref_stats['50/50 buy & hold'])
    with tabs[0]:
        for cols,keys in [(st.columns(4),['Total return','Annualised return','Sharpe (zero RF)','Max drawdown']),(st.columns(4),['Annualised volatility','Sortino (zero target)','Trades','Win rate'])]:
            for col,k in zip(cols,keys):
                v=m[k]; col.metric(k,display(k,v),help=HELP[k])
        for col,k in zip(st.columns(4),['Calmar ratio','Profit factor','Average trade P&L','Time invested']):
            col.metric(k,display(k,m[k]),help=HELP[k])
        for col,k in zip(st.columns(3),['Annualised turnover','Trading costs','Borrow costs']):
            col.metric(k,display(k,m[k]),help=HELP[k])
        if profit_screen and m['Total return']<=0: st.warning('The locked candidate did not make money in the final holdout. This is a genuine failed validation of generalisation; no replacement candidate has been selected using the final result.')
        st.markdown('#### Research interpretation (deterministic agent)'); st.write(narrative)
        equity=pd.concat([ledger.Equity.rename('Strategy'),refs],axis=1)/c.capital
        st.markdown('#### Growth of capital | matched evaluation window')
        st.line_chart(equity)
        st.caption('Buy-and-hold assets, equal-weight buy-and-hold and zero-yield cash are frictionless references, not risk-matched benchmarks. X/Y follow the selected ticker order.')
        st.markdown('#### Drawdown'); st.line_chart((ledger.Equity/np.maximum.accumulate(np.r_[c.capital,ledger.Equity.to_numpy()])[1:]-1).rename('Drawdown'))
    with tabs[1]:
        st.line_chart(p/p.iloc[0]); st.markdown('#### Standardised signal and thresholds'); scores=sig.loc[cut:,'z'].rename('Signal').to_frame(); scores['Short entry']=c.entry; scores['Long entry']=-c.entry; scores['Mean']=0.; st.line_chart(scores)
        st.markdown('#### Dynamic hedge beta'); st.line_chart(sig.beta); st.markdown('#### Executed portfolio weights'); st.line_chart(ledger[['Weight X','Weight Y']]); st.dataframe(sig.loc[cut:].query("event != ''")[['z','beta','event']],use_container_width=True)
        st.caption('Positive signal means Y is expensive relative to X; short spread means short Y, long X. Regression beta is a log-price elasticity used for approximate dollar hedging, not a share ratio. Gatev uses equal-dollar weights and normalised price distance, not regression beta. Orders use the previous common session’s signal and execute at the next close.')
    rows=[]; curves={}; errors=[]
    for method_ in (METHODS if compare and not profit_screen else (c.method,)):
        try:
            cc=Config(**{**asdict(c),'method':method_}); l,_,t,_,_=backtest(p,cc); rows.append({'Model':method_,**metrics(l,t,cc.capital)}); curves[method_]=l.Equity/cc.capital
        except Exception as e: errors.append(f'{method_}: {e}')
    comparisons=pd.DataFrame(rows)
    with tabs[2]:
        st.line_chart(pd.DataFrame(curves)); st.dataframe(comparisons,hide_index=True,use_container_width=True)
        st.caption('Only the locked model is shown for profitability-aware discovery to avoid selecting a model after seeing the final holdout.' if profit_screen else 'Comparison is exploratory, not a method-selection guarantee. Selecting a winner on this holdout requires a fresh test period. Each model starts flat at the holdout boundary.')
        for error in errors: st.warning(error)
    with tabs[3]:
        for i in range(0,len(d),3):
            for col,(k,v) in zip(st.columns(3),list(d.items())[i:i+3]):
                col.metric(k,display(k,v),help=HELP.get(k))
        with st.expander('Full metric dictionary and practical interpretation'):
            st.dataframe(pd.DataFrame(HELP.items(),columns=['Metric','Meaning and interpretation']),hide_index=True,use_container_width=True)
        st.markdown('''**Cointegration:** Tests whether a fitted log-price combination is stationary; a low Engle–Granger p-value rejects the no-cointegration null under assumptions. Correlation alone is not sufficient. The ordinary residual ADF p-value is descriptive and is not a valid replacement for Engle–Granger critical values.

**Half-life:** Estimated sessions for an AR(1) deviation to halve; only defined here for a positive stationary coefficient less than one.

**Kalman Filter:** Predicts the log-price relationship, scores the innovation relative to predicted uncertainty and updates its hedge beta. The process and measurement noise are calibrated using only the initial training window.

**Rolling OLS / fixed OLS:** Regression using the preceding rolling window or the full training sample, respectively. Bollinger ratio uses a fixed unit log-price beta. OU spread estimates an AR(1) equilibrium and volatility from prior observations.

**Annualised return:** Compounded equity growth scaled to 252 sessions per year. Sharpe is annualised mean daily excess return over a zero risk-free rate divided by volatility. Sortino uses downside deviations from zero. Maximum drawdown is the worst decline from a prior equity peak. Win rate counts profitable closed round trips after costs.

**Assumptions:** Common-date adjusted daily closes; one common-session execution delay; daily target rebalancing; no interest on cash, dividends represented via adjusted prices, constant borrow cost, no margin calls, market impact or borrow availability. Same quote currency only. Cross-market close timing, corporate actions, data errors and changing borrow terms can affect real results. No true intraday execution or automatic order placement.''')
    with tabs[5]:
        st.subheader('Benchmark comparison | net strategy versus frictionless references')
        st.dataframe(ref_table.style.format({k:'{:.2%}' if k in PCT else '{:.2f}' for k in ref_keys},na_rep='N/A'),hide_index=True,use_container_width=True)
        st.caption('All references use the same common closing dates and zero risk-free convention. 50/50 is initial equal-weight buy-and-hold, not daily rebalancing.')
        st.subheader('Execution cost sensitivity')
        try:
            stress=cost_stress(p,c)
            st.dataframe(stress[['Cost multiple','Fee bps','Borrow %','Total return','Sharpe (zero RF)','Max drawdown','Trading costs','Borrow costs']].style.format({'Total return':'{:.2%}','Max drawdown':'{:.2%}','Sharpe (zero RF)':'{:.2f}','Trading costs':'{:,.2f}','Borrow costs':'{:,.2f}'},na_rep='N/A'),hide_index=True,use_container_width=True)
            st.line_chart(stress.set_index('Cost multiple')[['Total return','Max drawdown']])
            st.caption('0×, 1×, 2× and 3× of configured trading and borrow costs; identical signal parameters. A material deterioration is evidence of execution sensitivity.')
        except Exception as e:
            stress=pd.DataFrame({'Status':[str(e)]}); st.warning(str(e))
        st.subheader('Expanding-window walk-forward validation')
        try:
            folds,wf=walk_forward(p,c,3)
            st.dataframe(folds[['Fold','Training end','Test start','Test end','Total return','Sharpe (zero RF)','Max drawdown','Trades']].style.format({'Total return':'{:.2%}','Max drawdown':'{:.2%}','Sharpe (zero RF)':'{:.2f}'},na_rep='N/A'),hide_index=True,use_container_width=True)
            st.line_chart(pd.concat([ledger.Equity.rename('Single holdout'),wf],axis=1)/c.capital)
            st.metric('Walk-forward compound return',display('Total return',wf.iloc[-1]/c.capital-1),help='Capital carries across three disjoint evaluation blocks. Each block recalibrates on expanding prior history, starts flat and liquidates at its end. No optimisation or model selection is performed.')
            st.caption('Three non-overlapping evaluation blocks with expanding training; fixed hyperparameters, capital compounded between blocks. Fold-boundary liquidation adds costs. These windows are not independent of research decisions and do not constitute nested optimisation.')
        except Exception as e:
            folds=pd.DataFrame({'Status':[str(e)]}); st.warning(str(e))
    with tabs[6]:
        st.subheader('Does a longer training history improve the relationship?')
        st.caption('Compare the original formation period with 3, 5 and 10 years before the SAME holdout start. Parameters, evaluation dates and starting capital are fixed. More data may improve statistical power, but stale regimes may weaken estimates. No best-window selection or optimisation.')
        hist_key=(tuple(p.columns),str(p.index[0]),str(p.index[-1]),str(c),str(cut))
        if st.button('Compare training histories',key='history_compare',disabled=source!='Yahoo Finance',help='Retrieve up to ten years of prior training prices for this pair; no extra paid API.'):
            try:
                with st.spinner('Fetching extended history and testing fixed holdout dates...'):
                    earlier=min(p.index[0],cut-pd.DateOffset(years=10))
                    extended,extended_unit=download(tuple(p.columns),str(earlier.date()),str((p.index[-1]+pd.Timedelta(days=1)).date()))
                    if extended_unit!=unit: raise ValueError('Quote currency changed.')
                    # Keep original observed holdout prices unchanged.
                    extended=pd.concat([extended.loc[extended.index<p.index[0]],p]).sort_index()
                    table=history_sensitivity(extended,c,cut,p.index[0])
                    st.session_state['history_result']=(hist_key,table)
            except Exception as e: st.warning(f'Longer history unavailable: {e}')
        if source!='Yahoo Finance': st.info('Extended-history comparison is available for Yahoo Finance research. CSV users can supply a longer history manually.')
        cached_history=st.session_state.get('history_result')
        if cached_history and cached_history[0]==hist_key:
            ht=cached_history[1]
            cols=[k for k in ['Window','Actual start','Training sessions','Holdout start','Holdout end','Engle-Granger p-value','Total return','Sharpe (zero RF)','Max drawdown','Trades','Status'] if k in ht]
            st.dataframe(ht[cols].style.format({k:'{:.2%}' for k in ['Total return','Max drawdown'] if k in ht},na_rep='N/A'),hide_index=True,use_container_width=True)
            st.download_button('Download history comparison',ht.to_csv(index=False),'history_sensitivity.csv','text/csv')
            st.caption('This is sensitivity analysis on an already observed holdout. Selecting the best result would require a new unseen evaluation period.')
    with tabs[4]:
        st.dataframe(trades,hide_index=True,use_container_width=True); st.dataframe(ledger,use_container_width=True)
        st.download_button('Download Excel research report',excel_bytes(p,c,ledger,sig,trades,m,d,narrative,comparisons,unit,source,ref_table,stress,folds),'pairs_research.xlsx','application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
except Exception as e:
    st.error(f'Analysis could not complete for {" / ".join(p.columns)}: {e}')
    st.caption('Market data was retrieved. Try a longer date range, a different model or a different pair. Scanner results, if available, are shown above.')
