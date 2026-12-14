"""Small, fixed-rule portfolio research: no model or parameter optimisation."""
from dataclasses import dataclass
import numpy as np
import pandas as pd
from sa_release_26.engine import Config, signals, reference_metrics
from sa_adaptive_27.engine import execute

PAIRS=(('KO','PEP'),('V','MA'),('XOM','CVX'),('JPM','BAC'),('EWA','EWC'),('SPY','QQQ'))
SYMBOLS=tuple(dict.fromkeys(s for pair in PAIRS for s in pair))
START='2015-01-01'
END='2025-01-01'
TEST_START='2021-01-01'

@dataclass(frozen=True)
class Settings:
    capital:float=100000.
    fee:float=5.
    borrow:float=2.
    slots:int=3

def pair_block(p,pair,block,s,capital,cost_multiple=1):
    """Same 252-session warmup and flat-to-flat trading for validation and evaluation."""
    start=block.index[0]
    history=p.loc[p.index<start,list(pair)].tail(252)
    if len(history)<252: raise ValueError('Need 252 prior common sessions.')
    q=pd.concat([history,block[list(pair)]])
    cfg=Config(method='Bollinger ratio',window=60,entry=2.,exit=.25,stop=4.,
               capital=capital,gross=1.,cost_bps=s.fee,borrow_pct=s.borrow,max_hold=40)
    sig=signals(q,cfg,len(history))
    return execute(q,sig,len(history),capital,s.fee*cost_multiple,s.borrow*cost_multiple)

def validate_pair(p,pair,prior,s):
    returns=[]; stress=[]; trades=0
    for b in prior:
        l,n=pair_block(p,pair,b,s,1.)
        ls,_=pair_block(p,pair,b,s,1.,2)
        returns.append(float(l.Equity.iloc[-1]-1))
        stress.append(float(ls.Equity.iloc[-1]-1)); trades+=n
    net=float(np.prod(1+np.array(returns))-1)
    doubled=float(np.prod(1+np.array(stress))-1)
    positive=sum(r>0 for r in returns)
    return {'Pair':' / '.join(pair),'X':pair[0],'Y':pair[1],'Validation return':net,
            'Double-cost return':doubled,'Positive quarters':positive,'Validation trades':trades,
            'Eligible':bool(net>0 and doubled>0 and positive>=2 and trades>=4)}

def trend_benchmark(p,dates,s):
    """Fixed 200-session SPY trend, next-close trading, long or zero-yield cash."""
    close=p.SPY
    signal=(close>close.rolling(200,min_periods=200).mean()).shift(1,fill_value=False)
    cash=float(s.capital); shares=0.; records=[]
    for i,day in enumerate(dates):
        px=float(close.loc[day]); equity=cash+shares*px
        target=bool(signal.loc[day]) and i<len(dates)-1
        fee=0.
        if target and shares==0:
            notional=equity/(1+s.fee/10000); fee=notional*s.fee/10000
            shares=notional/px; cash=equity-notional-fee
        elif not target and shares!=0:
            notional=shares*px; fee=notional*s.fee/10000
            cash+=notional-fee; shares=0.
        records.append((cash+shares*px,fee,int(shares>0)))
    return pd.DataFrame(records,index=dates,columns=['Equity','Fee','Invested'])

def run(p,s=Settings(),test_start=TEST_START):
    p=p.copy(); p.index=pd.to_datetime(p.index)
    p=p.sort_index().loc[:,list(SYMBOLS)].apply(pd.to_numeric,errors='raise')
    if p.index.has_duplicates or not np.isfinite(p.to_numpy()).all() or (p<=0).any().any(): raise ValueError('Need complete positive common-date prices.')
    if not (s.capital>0 and 1<=s.slots<=3 and s.fee>=0 and s.borrow>=0): raise ValueError('Invalid portfolio settings.')
    ts=pd.Timestamp(test_start)
    if ts.day!=1 or ts.month not in (1,4,7,10): raise ValueError('First trading date must be a calendar quarter start.')
    blocks=[b for _,b in p.groupby(p.index.to_period('Q'))]
    equity=s.capital; ledgers=[]; quarters=[]; rankings=[]
    for i,b in enumerate(blocks):
        if b.index[0]<ts: continue
        if i<4: raise ValueError('Need four prior validation quarters plus a 252-session warmup.')
        prior=blocks[i-4:i]
        rows=[validate_pair(p,pair,prior,s) for pair in PAIRS]
        rows.sort(key=lambda r:(not r['Eligible'],-r['Validation return'],r['Pair']))
        chosen=[r for r in rows if r['Eligible']][:s.slots]
        start=b.index[0]; opening=equity; sleeve=opening/s.slots; cash=opening-len(chosen)*sleeve
        l=pd.DataFrame(0.,index=b.index,columns=['Equity','Fee','Borrow','Turnover','Gross notional'])
        l['Equity']=cash; trades=0
        for r in rows:
            r.update({'Quarter':str(start.to_period('Q')),'Selection data end':prior[-1].index[-1],'Selected':r in chosen,'Realised return':np.nan})
        for r in chosen:
            pair=(r['X'],r['Y'])
            sub,n=pair_block(p,pair,b,s,sleeve)
            l+=sub[l.columns]; trades+=n
            r['Realised return']=float(sub.Equity.iloc[-1]/sleeve-1)
        l['Return']=l.Equity.pct_change()
        l.iloc[0,l.columns.get_loc('Return')]=l.Equity.iloc[0]/opening-1
        equity=float(l.Equity.iloc[-1]); ledgers.append(l); rankings.extend(rows)
        quarters.append({'Quarter':str(start.to_period('Q')),'Trading start':start,'Trading end':b.index[-1],
                         'Selection data end':prior[-1].index[-1],'Selected pairs':len(chosen),
                         'Cash budget':1-len(chosen)/s.slots,'Net return':equity/opening-1,
                         'End equity':equity,'Trades':trades})
    if not ledgers: raise ValueError('No trading quarters in the selected interval.')
    ledger=pd.concat(ledgers); q=pd.DataFrame(quarters); rank=pd.DataFrame(rankings)
    trend=trend_benchmark(p,ledger.index,s)
    benchmark=p.SPY.loc[ledger.index]/p.SPY.loc[ledger.index[0]]*s.capital
    curves=pd.DataFrame({'Pairs portfolio':ledger.Equity,'SPY 200-day trend':trend.Equity,'SPY buy & hold':benchmark,'Cash':s.capital})
    summary=pd.DataFrame([{'Strategy':n,**reference_metrics(curves[n],s.capital)} for n in curves])
    costs={'Trading costs':float(ledger.Fee.sum()),'Borrow costs':float(ledger.Borrow.sum()),
           'Trading P&L before recorded costs':float(ledger.Equity.iloc[-1]-s.capital+ledger.Fee.sum()+ledger.Borrow.sum()),
           'Closed pair trades':int(q.Trades.sum()),'Trend fees':float(trend.Fee.sum())}
    return ledger,q,rank,curves,summary,costs
