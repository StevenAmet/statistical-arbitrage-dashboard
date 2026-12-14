"""Publication-method research, distinct from the modern risk-managed engine."""
import numpy as np
import pandas as pd
from scipy.io import loadmat

CHAN_START='2006-04-26'
CHAN_END='2012-04-10'  # exclusive: last trading date 9 April 2012
GATEV_PAPER='https://doi.org/10.1093/rfs/hhj020'
GATEV_FIGURE='https://depot.som.yale.edu/icf/papers/fileuploads/2573/original/08-03.pdf#page=44'
CHAN_BOOK='https://www.wiley.com/en-ie/algorithmic-trading-winning-strategies-and-their-rationale-p-9781118460146'
CHAN_COMPANION='https://www.wiley.com/go/algotrading'

def validated_prices(p,columns,start,end):
    p=p.copy()
    p.index=pd.to_datetime(p.index,errors='raise')
    p=p.loc[~p.index.duplicated(keep='last')].sort_index().loc[start:pd.Timestamp(end)-pd.Timedelta(days=1),list(columns)]
    p=p.apply(pd.to_numeric,errors='raise')
    if p.empty or not np.isfinite(p.to_numpy()).all() or (p<=0).any().any():
        raise ValueError('Provide complete, positive, finite daily price levels for both securities.')
    return p

def read_price_csv(file,columns,start,end):
    p=pd.read_csv(file,parse_dates=['Date']).set_index('Date')
    return validated_prices(p,columns,start,end)

def read_chan_mat(file):
    """Read the author's companion ETF matrix; no redistribution of its data."""
    data=loadmat(file,squeeze_me=True)
    symbols=[str(s).strip() for s in np.asarray(data['syms']).ravel()]
    dates=pd.to_datetime([str(int(x)) for x in np.asarray(data['tday']).ravel()],format='%Y%m%d')
    close=np.asarray(data['cl'],dtype=float)
    return validated_prices(pd.DataFrame(close,index=dates,columns=symbols),('EWA','EWC'),CHAN_START,CHAN_END)

def chan_example(p):
    """Independent Python implementation of Example 3.3 equations and return convention."""
    p=validated_prices(p,('EWA','EWC'),CHAN_START,CHAN_END)
    if len(p)<100: raise ValueError('Insufficient historical observations.')
    a=p.to_numpy(); n=len(a)
    beta=np.zeros(2); covariance=np.zeros((2,2))
    process=np.eye(2)*(.0001/(1-.0001)); noise=.001
    positions=np.zeros((n,2)); error=np.zeros(n); sigma=np.zeros(n); slopes=np.zeros(n); intercept=np.zeros(n); side=np.zeros(n)
    long=False; short=False
    for i,(x,y) in enumerate(a):
        h=np.array([x,1.]); prior=covariance+process if i else covariance.copy()
        error[i]=y-h@beta; var=float(h@prior@h+noise); sigma[i]=np.sqrt(var)
        gain=prior@h/var; beta=beta+gain*error[i]
        covariance=prior-np.outer(gain,h)@prior
        slopes[i],intercept[i]=beta
        # Separate long and short states; equality carries the previous state.
        if error[i]<-sigma[i]: long=True
        elif error[i]>-sigma[i]: long=False
        if error[i]>sigma[i]: short=True
        elif error[i]<sigma[i]: short=False
        side[i]=int(long)-int(short)
        positions[i]=side[i]*np.array([-beta[0],1.])*a[i]
    r=np.zeros(n)
    gross=np.abs(positions[:-1]).sum(axis=1)
    pnl=np.sum(positions[:-1]*(a[1:]/a[:-1]-1),axis=1)
    r[1:]=np.divide(pnl,gross,out=np.zeros(n-1),where=gross>0)
    equity=np.cumprod(1+r); sd=np.std(r,ddof=1)
    result=pd.DataFrame({'EWA':a[:,0],'EWC':a[:,1],'Innovation':error,'Prediction SD':sigma,'Z':error/sigma,'Hedge shares':slopes,'Intercept':intercept,'Signal':side,'Daily return':r,'Growth':equity},index=p.index)
    m={'APR':float(equity[-1]**(252/n)-1),'Sharpe':float(np.sqrt(252)*r.mean()/sd) if sd>0 else np.nan,'Total return':float(equity[-1]-1),'Max drawdown':float(np.min(equity/np.maximum.accumulate(np.r_[1.,equity])[1:]-1))}
    return result,m

def gatev_figure(p,trade_start='1963-08-01',trade_end='1964-02-01',delay=0):
    """Figure 1 single pair, 12m formation/6m trading, fixed shares per round trip.
    P&L expressed per one dollar committed to the long leg, before costs.
    """
    if delay not in (0,1): raise ValueError('Execution delay must be zero or one session.')
    start=pd.Timestamp(trade_start); end=pd.Timestamp(trade_end); formation=start-pd.DateOffset(years=1)
    p=validated_prices(p,('Kennecott','Uniroyal'),str(formation.date()),str(end.date()))
    f=p.loc[p.index<start]; t=p.loc[p.index>=start]
    if len(f)<200 or len(t)<100 or f.index[0]>formation+pd.Timedelta(days=10) or t.index[-1]<end-pd.Timedelta(days=10):
        raise ValueError('Need the complete 12-month formation and six-month trading period, including the original historical observations.')
    norm=p/p.iloc[0]; gap=norm.iloc[:,1]-norm.iloc[:,0]
    sd=float(gap.loc[f.index].std(ddof=1))
    if sd<=0: raise ValueError('Zero formation spread volatility.')
    prices=t.to_numpy(); g=gap.loc[t.index].to_numpy(); target=0; signal=[]
    for z in g:
        if target==1 and z>=0: target=0
        elif target==-1 and z<=0: target=0
        elif target==0 and abs(z)>2*sd: target=-1 if z>0 else 1
        signal.append(target)
    desired=np.asarray(signal,dtype=int)
    if delay: desired=np.r_[0,desired[:-1]]
    desired[-1]=0
    side=0; shares=np.zeros(2); cash=0.; records=[]; trades=[]; entry=None; base=0.
    for i,px in enumerate(prices):
        want=int(desired[i])
        if side and want!=side:
            cash+=float(shares@px); trades.append({'Entry':entry,'Exit':t.index[i],'PnL per $1 long':cash-base}); shares[:]=0; side=0
        if not side and want:
            entry=t.index[i]; base=cash; shares=want*np.array([-1.,1.])/px
            cash-=float(shares@px); side=want
        records.append({'Kennecott normalised':norm.loc[t.index[i],'Kennecott'],'Uniroyal normalised':norm.loc[t.index[i],'Uniroyal'],'Gap':g[i],'Open':int(side!=0),'Cumulative P&L per $1 long':cash+float(shares@px)})
    return pd.DataFrame(records,index=t.index),pd.DataFrame(trades,columns=['Entry','Exit','PnL per $1 long']),sd


# Printed companion-script reference, rather than only the rounded book figures.
CHAN_REFERENCE_APR=.262252
CHAN_REFERENCE_SHARPE=2.361162

def chan_replication_check(p,m):
    import hashlib
    q=validated_prices(p,('EWA','EWC'),CHAN_START,CHAN_END)
    digest=hashlib.sha256(q.to_csv(float_format='%.10f',date_format='%Y-%m-%d').encode()).hexdigest()
    complete=(q.index[0]==pd.Timestamp(CHAN_START) and q.index[-1]==pd.Timestamp('2012-04-09') and len(q)==1500)
    return {'sessions':len(q),'complete_window':complete,'sha256':digest,
            'apr_gap_pp':100*(m['APR']-CHAN_REFERENCE_APR),'sharpe_gap':m['Sharpe']-CHAN_REFERENCE_SHARPE,
            'matches_printed_reference':bool(complete and abs(m['APR']-CHAN_REFERENCE_APR)<=.0000006 and abs(m['Sharpe']-CHAN_REFERENCE_SHARPE)<=.0000006)}
