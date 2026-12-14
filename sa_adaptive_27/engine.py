"""Adaptive relative-value portfolio: causal quarterly selection and sleeve accounting."""
from dataclasses import dataclass, replace
from itertools import combinations
import numpy as np
import pandas as pd
from statsmodels.tsa.stattools import coint
from sa_release_26.engine import Config, METHODS, signals, reference_metrics

UNIVERSE=('KO','PEP','JPM','BAC','WFC','C','GS','MS','XOM','CVX','COP','SLB','V','MA','HD','LOW','MCD','SBUX','PG','WMT',
          'SPY','QQQ','IWM','EWA','EWC','EWU','EWG','EWQ','XLF','XLE')
START='2015-01-01'
END='2025-01-01'
TEST_START='2021-01-01'

@dataclass(frozen=True)
class AdaptiveConfig:
    capital:float=100000.
    cost_bps:float=5.
    borrow_pct:float=2.
    gross:float=1.
    slots:int=5
    shortlist:int=8
    correlation_pool:int=24
    formation_years:int=2
    validation_years:int=2
    min_sharpe:float=.5
    min_trades:int=5
    max_drawdown:float=.20

def model_grid(c):
    # Predeclared small grid: no parameter chosen from forward trading results.
    for method in METHODS:
        for window,entry in ((40,1.5),(80,2.0)):
            yield Config(method=method,window=window,entry=entry,exit=.25,stop=4.,
                         delta=.0001,capital=c.capital,gross=c.gross,cost_bps=c.cost_bps,
                         borrow_pct=c.borrow_pct,max_hold=40)

def prepare(p):
    p=p.copy(); p.index=pd.to_datetime(p.index)
    if p.index.has_duplicates or p.columns.has_duplicates:
        raise ValueError('Duplicate dates or symbols.')
    p=p.sort_index().apply(pd.to_numeric,errors='raise')
    if not 2<=len(p.columns)<=50: raise ValueError('Choose 2–50 distinct securities.')
    if not np.isfinite(p.to_numpy()).all() or (p<=0).any().any():
        raise ValueError('Adaptive engine requires complete, positive common-date price series.')
    return p

def shortlist_pairs(formation,c):
    """Rank ALL pairs by formation return correlation, then test a bounded subset."""
    corr=formation.pct_change().corr()
    rows=[(a,b,float(corr.loc[a,b])) for a,b in combinations(formation.columns,2)]
    rows.sort(key=lambda r:(-r[2] if np.isfinite(r[2]) else np.inf,r[0],r[1]))
    checked=[]
    for a,b,r in rows[:c.correlation_pool]:
        if not np.isfinite(r) or r<.30: continue
        x,y=np.log(formation[[a,b]].to_numpy()).T
        if np.std(x)<1e-10: continue
        beta=float(np.linalg.lstsq(np.column_stack([x,np.ones(len(x))]),y,rcond=None)[0][0])
        if beta<=0: continue
        try:
            # Fixed lag for predictable computation and a predeclared test.
            pv=float(coint(y,x,maxlag=5,autolag=None)[1])
            if np.isfinite(pv): checked.append((a,b,r,pv))
        except (ValueError,np.linalg.LinAlgError): continue
    checked.sort(key=lambda r:(r[3],-r[2],r[0],r[1]))
    # Conservative adjustment over the full universe; untested pairs assigned p=1.
    m=len(rows); harm=np.sum(1/np.arange(1,m+1)); pv=np.array([r[3] for r in checked]+[1.]*(m-len(checked)))
    adj=np.minimum(1,np.minimum.accumulate((pv*m*harm/np.arange(1,m+1))[::-1])[::-1])
    return [dict(X=a,Y=b,Correlation=r,Formation_p=pv,Adjusted_p=float(adj[i]))
            for i,(a,b,r,pv) in enumerate(checked[:c.shortlist])],m,len(checked)

def execute(p,sig,cut,capital,cost_bps,borrow_pct):
    """Exact daily mark-to-market, next-close execution, final liquidation.
    Signal arrays are reused for friction scenarios; no future information in targets.
    """
    price=p.to_numpy(dtype=float)
    target=sig[['target_x','target_y']].to_numpy(dtype=float)
    direction=sig.signal.to_numpy(dtype=int)
    holdings=np.zeros(2); cash=float(capital); equity=float(capital)
    rows=[]; trades=0; prev=0
    for i in range(cut,len(p)):
        before=equity
        holdings*=price[i]/price[i-1]
        borrow=max(0.,-np.minimum(holdings,0).sum())*borrow_pct/100/252
        cash-=borrow; pre=cash+holdings.sum()
        if pre<=0: raise ValueError('Sleeve exhausted capital.')
        side=int(direction[i-1]) if i<len(p)-1 else 0
        desired=pre*target[i-1] if i<len(p)-1 else np.zeros(2)
        turnover=float(np.abs(desired-holdings).sum())
        fee=turnover*cost_bps/10000
        cash-=float((desired-holdings).sum())+fee
        holdings=desired; equity=float(cash+holdings.sum())
        if equity<=0: raise ValueError('Sleeve exhausted capital after fees.')
        if prev!=0 and side==0: trades+=1
        prev=side
        rows.append((equity,equity/before-1,fee,borrow,turnover,float(np.abs(holdings).sum()),side))
    return pd.DataFrame(rows,index=p.index[cut:],columns=['Equity','Return','Fee','Borrow','Turnover','Gross notional','Position']),trades

def validate_candidates(history,c):
    """history ends BEFORE the next quarter. Return one configuration per pair."""
    boundary=history.index[-1]+pd.Timedelta(days=1)
    val_start=boundary-pd.DateOffset(years=c.validation_years)
    form_start=val_start-pd.DateOffset(years=c.formation_years)
    h=history.loc[form_start:]
    cut=int((h.index<val_start).sum())
    if cut<220 or len(h)-cut<200: raise ValueError('Need sufficient formation and validation history.')
    pairs,n_pairs,n_tested=shortlist_pairs(h.iloc[:cut],c)
    checked=[]; attempts=0
    for r in pairs:
        q=h[[r['X'],r['Y']]]
        for cfg in model_grid(c):
            attempts+=1
            try:
                sig=signals(q,cfg,cut)
                l,n=execute(q,sig,cut,c.capital,c.cost_bps,c.borrow_pct)
                stress,_=execute(q,sig,cut,c.capital,2*c.cost_bps,2*c.borrow_pct)
                m=reference_metrics(l.Equity,c.capital)
                # First validation day is flat; use actual daily compounded returns.
                halves=np.array_split(l.Return.to_numpy(),2)
                sub=[float(np.prod(1+x)-1) for x in halves]
                ret=float(l.Equity.iloc[-1]/c.capital-1)
                doubled=float(stress.Equity.iloc[-1]/c.capital-1)
                sh=m['Sharpe (zero RF)']; dd=m['Max drawdown']
                ok=bool(ret>0 and np.isfinite(sh) and sh>=c.min_sharpe and dd>=-c.max_drawdown
                        and n>=c.min_trades and doubled>0 and min(sub)>0)
                checked.append({**r,'Model':cfg.method,'Window':cfg.window,'Entry':cfg.entry,
                                'Validation return':ret,'Validation Sharpe':sh,'Validation drawdown':dd,
                                'Validation trades':n,'Validation first half':sub[0],'Validation second half':sub[1],
                                'Double-cost return':doubled,'Eligible':ok,'config':cfg})
            except (ValueError,IndexError,np.linalg.LinAlgError,FloatingPointError):
                continue
    passing=sorted((r for r in checked if r['Eligible']),
                   key=lambda r:(-r['Validation Sharpe'],-r['Double-cost return'],r['Formation_p'],r['X'],r['Y'],r['Model'],r['Window']))
    chosen=[]; used=set()
    for r in passing:
        if r['X'] in used or r['Y'] in used: continue
        chosen.append(r); used.update((r['X'],r['Y']))
        if len(chosen)==c.slots: break
    audit={'Pairs screened':n_pairs,'Cointegration tests':n_tested,'Shortlisted':len(pairs),
           'Model attempts':attempts,'Valid model runs':len(checked),'Passing configurations':len(passing),
           'Formation start':h.index[0],'Validation start':h.index[cut],'Selection data end':h.index[-1]}
    return chosen,audit

def portfolio_backtest(prices,c=AdaptiveConfig(),test_start=TEST_START,progress=None):
    p=prepare(prices)
    if not (c.capital>0 and 0<c.gross<=1 and 1<=c.slots<=5 and 1<=c.shortlist<=12
            and c.shortlist<=c.correlation_pool<=60 and c.cost_bps>=0 and c.borrow_pct>=0):
        raise ValueError('Invalid portfolio settings.')
    future=p.loc[test_start:]
    if future.empty: raise ValueError('No trading dates after the test start.')
    blocks=[g for _,g in future.groupby(future.index.to_period('Q'))]
    capital=float(c.capital); ledgers=[]; selections=[]; quarters=[]
    for k,block in enumerate(blocks):
        start,end=block.index[0],block.index[-1]
        if progress: progress(k/len(blocks),f'Selecting portfolio for {start:%Y-%m-%d}')
        past=p.loc[p.index<start]
        chosen,audit=validate_candidates(past,c)
        # Refit on trailing formation + validation history, not on future returns.
        # Each sleeve starts flat, trades on next-close signals, and liquidates at quarter end.
        history_start=start-pd.DateOffset(years=c.formation_years+c.validation_years)
        train=past.loc[history_start:]; cut=len(train)
        joined=pd.concat([train,block])
        opening=capital; cash=opening*(1-len(chosen)/c.slots); allocation=opening/c.slots
        combined=pd.DataFrame(0.,index=block.index,columns=['Equity','Fee','Borrow','Turnover','Gross notional'])
        combined['Equity']=cash; total_trades=0
        for r in chosen:
            cfg=replace(r['config'],capital=allocation)
            q=joined[[r['X'],r['Y']]]
            sig=signals(q,cfg,cut)
            l,n=execute(q,sig,cut,allocation,c.cost_bps,c.borrow_pct)
            combined+=l[combined.columns]
            total_trades+=n
            selections.append({**{x:v for x,v in r.items() if x!='config'},
                               'Quarter':str(start.to_period('Q')),'Trade start':start,'Trade end':end,
                               'Weight':1/c.slots,'Allocated capital':allocation,
                               'Realised return':l.Equity.iloc[-1]/allocation-1,
                               'Realised P&L':l.Equity.iloc[-1]-allocation,'Realised trades':n,
                               'Selection data end':audit['Selection data end']})
        combined['Return']=combined.Equity.pct_change()
        combined.iloc[0,combined.columns.get_loc('Return')]=combined.Equity.iloc[0]/opening-1
        combined['Gross exposure']=combined['Gross notional']/combined.Equity
        capital=float(combined.Equity.iloc[-1])
        quarters.append({'Quarter':str(start.to_period('Q')),'Trade start':start,'Trade end':end,
                         **audit,'Selected pairs':len(chosen),'Unallocated cash weight':1-len(chosen)/c.slots,
                         'Net return':capital/opening-1,'End equity':capital,'Trades':total_trades,
                         'Trading costs':combined.Fee.sum(),'Borrow costs':combined.Borrow.sum()})
        ledgers.append(combined)
    if progress: progress(1.,'Portfolio calculation complete')
    ledger=pd.concat(ledgers); quarter=pd.DataFrame(quarters); selected=pd.DataFrame(selections)
    m=reference_metrics(ledger.Equity,c.capital)
    m.update({'Trades':int(quarter.Trades.sum()),'Trading costs':float(ledger.Fee.sum()),
              'Borrow costs':float(ledger.Borrow.sum()),'Profitable quarters':float((quarter['Net return']>0).mean()),
              'Cash-only quarters':int((quarter['Selected pairs']==0).sum()),
              'Average gross exposure':float(ledger['Gross exposure'].mean()),
              'Final equity':capital})
    normalized=future/future.iloc[0]
    benchmark=normalized.mean(axis=1)*c.capital
    refs=pd.DataFrame({'Adaptive portfolio':ledger.Equity,'Equal-weight buy & hold':benchmark,'Cash (zero yield)':c.capital})
    return ledger,quarter,selected,m,refs
