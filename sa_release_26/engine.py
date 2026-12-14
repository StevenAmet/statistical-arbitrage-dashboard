"""Causal daily-close pairs research engine."""
from dataclasses import dataclass, replace
from itertools import combinations
import numpy as np
import pandas as pd
from statsmodels.tsa.stattools import coint, adfuller
METHODS=('Kalman Filter','Rolling OLS','Fixed OLS','Bollinger ratio','OU spread','Distance pairs (Gatev)')
@dataclass(frozen=True)
class Config:
    method:str='Kalman Filter'
    window:int=60
    entry:float=2.
    exit:float=.25
    stop:float=4.
    delta:float=.0001
    capital:float=100000.
    gross:float=1.
    cost_bps:float=5.
    borrow_pct:float=2.
    train_fraction:float=.6
    max_hold:int=40

def clean(p):
    p=p.sort_index().loc[lambda d: ~d.index.duplicated(keep='last')].apply(pd.to_numeric,errors='coerce').replace([np.inf,-np.inf],np.nan).dropna()
    if p.shape[1]!=2 or (p<=0).any().any(): raise ValueError('Two positive price series required.')
    return p

def fit(x,y):
    if np.std(x)<1e-10: raise ValueError('Constant predictor series.')
    return np.linalg.lstsq(np.column_stack([x,np.ones(len(x))]),y,rcond=None)[0]

def diagnostics(p):
    p=clean(p); x,y=np.log(p.to_numpy()).T; b,a=fit(x,y); s=y-b*x-a; phi=fit(s[:-1],s[1:])[0]
    normalized=p/p.iloc[0]; distance=float(np.mean((normalized.iloc[:,1]-normalized.iloc[:,0])**2))
    return {'Normalised price distance (MSE)':distance,'Correlation (daily returns)':float(p.pct_change().corr().iloc[0,1]),'Engle-Granger p-value':float(coint(y,x)[1]),'Residual ADF p-value (descriptive)':float(adfuller(s,autolag='AIC')[1]),'Half-life (sessions)':float(-np.log(2)/np.log(phi)) if 0<phi<1 else np.nan,'Log-price hedge beta':float(b)}

def signals(p,c,cut):
    x,y=np.log(p.to_numpy()).T; n=len(x); w=c.window
    z=np.full(n,np.nan); betas=z.copy(); spread=z.copy()
    theta=fit(x[:w],y[:w]); ve=max(float(np.var(y[:w]-theta[0]*x[:w]-theta[1],ddof=2)),1e-8); cov=np.eye(2)*ve; q=np.eye(2)*ve*c.delta/(1-c.delta)
    fixed=fit(x[:cut],y[:cut]) if c.method in ('Fixed OLS','OU spread') else None
    if c.method=='Distance pairs (Gatev)':
        gap=np.exp(y-y[0])-np.exp(x-x[0])
        distance_sd=np.std(gap[:cut],ddof=1)
    for t in range(w,n):
        if c.method=='Distance pairs (Gatev)':
            if t<cut: continue
            beta=1.; spread[t]=gap[t]
            if distance_sd>1e-10: z[t]=gap[t]/distance_sd
        elif c.method=='Kalman Filter':
            h=np.array([x[t],1.]); prior=cov+q; innovation=y[t]-h@theta; var=h@prior@h+ve
            beta=theta[0]; z[t]=innovation/np.sqrt(var); spread[t]=innovation; k=prior@h/var; theta=theta+k*innovation; m=np.eye(2)-np.outer(k,h); cov=m@prior@m.T+ve*np.outer(k,k)
        else:
            if fixed is not None and t<cut: continue
            if c.method=='Bollinger ratio': beta,a=1.,0.
            elif c.method=='Rolling OLS': beta,a=fit(x[t-w:t],y[t-w:t])
            else: beta,a=fixed
            s=y[t]-beta*x[t]-a; hist=y[t-w:t]-beta*x[t-w:t]-a; spread[t]=s
            if c.method=='OU spread':
                phi,inter=fit(hist[:-1],hist[1:]); mu,sig=(inter/(1-phi),np.std(hist[1:]-phi*hist[:-1]-inter,ddof=1)/np.sqrt(1-phi**2)) if 0<phi<1 else (np.nan,np.nan)
            else: mu,sig=np.mean(hist),np.std(hist,ddof=1)
            if sig>1e-10: z[t]=(s-mu)/sig
        betas[t]=beta
    direction=0; age=0; weights=np.zeros((n,2)); side=np.zeros(n); events=['']*n
    for t in range(cut,n):
        score,b=z[t],betas[t]
        if not np.isfinite(score) or not np.isfinite(b) or b<=0:
            if direction: events[t]='Invalid model exit'
            direction=0; age=0; continue
        if direction:
            age+=1
            if (direction==1 and score>=-c.exit) or (direction==-1 and score<=c.exit): events[t]='Mean exit'; direction=0; age=0
            elif (direction==1 and score<=-c.stop) or (direction==-1 and score>=c.stop) or age>=c.max_hold: events[t]='Risk exit'; direction=0; age=0
        elif c.entry<=abs(score)<c.stop:
            direction=-1 if score>0 else 1; events[t]='Long spread' if direction==1 else 'Short spread'; age=0
        side[t]=direction; weights[t]=direction*c.gross*np.array([-b,1.])/(1+abs(b))
    return pd.DataFrame({'z':z,'beta':betas,'spread':spread,'signal':side,'event':events,'target_x':weights[:,0],'target_y':weights[:,1]},index=p.index)

def backtest(prices,c=Config(),cut_override=None):
    p=clean(prices); cut=int(len(p)*c.train_fraction) if cut_override is None else int(cut_override)
    if not (c.method in METHODS and 0<=c.exit<c.entry<c.stop and 0<c.delta<1 and c.capital>0 and 0<c.gross<=2 and c.cost_bps>=0 and c.borrow_pct>=0): raise ValueError('Invalid risk or strategy settings.')
    if c.window<20 or cut<c.window+20 or len(p)-cut<30: raise ValueError('Insufficient calibration and holdout data.')
    sig=signals(p,c,cut); ret=p.pct_change().fillna(0).to_numpy(); capital=c.capital; holdings=np.zeros(2); cash=capital; records=[]; trades=[]; prev=0
    for t in range(cut,len(p)):
        start=capital; holdings*=1+ret[t]; borrow=max(0.,-np.minimum(holdings,0).sum())*c.borrow_pct/100/252; cash-=borrow; pre=cash+holdings.sum(); target=sig.iloc[t-1][['target_x','target_y']].to_numpy(dtype=float); side=int(sig.iloc[t-1].signal)
        if t==len(p)-1: target=np.zeros(2); side=0
        if pre<=0: raise ValueError('Strategy exhausted capital.')
        desired=pre*target; turnover=float(np.abs(desired-holdings).sum()); fee=turnover*c.cost_bps/10000; cash-=float((desired-holdings).sum())+fee; holdings=desired; capital=float(cash+holdings.sum())
        if capital<=0: raise ValueError('Strategy exhausted capital after costs.')
        if prev==0 and side!=0: trade_start=p.index[t]; trade_equity=pre; trade_direction=side
        if prev!=0 and side==0: trades.append({'Entry':trade_start,'Exit':p.index[t],'Direction':'Long spread' if trade_direction==1 else 'Short spread','PnL':capital-trade_equity,'Return':capital/trade_equity-1})
        prev=side; records.append({'Date':p.index[t],'Equity':capital,'Return':capital/start-1,'Fee':fee,'Borrow':borrow,'Turnover':turnover,'Position':side,'Weight X':holdings[0]/capital,'Weight Y':holdings[1]/capital})
    return pd.DataFrame(records).set_index('Date'),sig,pd.DataFrame(trades,columns=['Entry','Exit','Direction','PnL','Return']),diagnostics(p.iloc[:cut]),p.index[cut]

def metrics(l,t,capital):
    r=l.Return; e=l.Equity; peak=np.maximum.accumulate(np.r_[capital,e.to_numpy()])[1:]; sd=r.std(ddof=1); downside=np.sqrt(np.mean(np.minimum(r,0)**2)); years=len(r)/252
    wins=t.loc[t.PnL>0,'PnL'].sum(); losses=-t.loc[t.PnL<0,'PnL'].sum(); dd=float((e/peak-1).min()); ann=(e.iloc[-1]/capital)**(1/years)-1
    return {'Calmar ratio':ann/abs(dd) if dd<0 else np.nan,'Profit factor':wins/losses if losses>0 else np.nan,'Average trade P&L':float(t.PnL.mean()) if len(t) else np.nan,'Time invested':float((l.Position!=0).mean()),'Annualised turnover':float((l.Turnover/l.Equity).mean()*252),'Total return':e.iloc[-1]/capital-1,'Annualised return':(e.iloc[-1]/capital)**(1/years)-1,'Annualised volatility':sd*np.sqrt(252),'Sharpe (zero RF)':r.mean()/sd*np.sqrt(252) if sd>0 else np.nan,'Sortino (zero target)':r.mean()/downside*np.sqrt(252) if downside>0 else np.nan,'Max drawdown':(e/peak-1).min(),'Trades':len(t),'Win rate':float((t.PnL>0).mean()) if len(t) else np.nan,'Trading costs':l.Fee.sum(),'Borrow costs':l.Borrow.sum()}

def scan(prices,train_fraction=.6):
    p=prices.sort_index().replace([np.inf,-np.inf],np.nan).dropna(); cut=int(len(p)*train_fraction)
    if cut<80: raise ValueError('Need 80 common training dates.')
    rows=[]
    for a,b in combinations(p.columns,2):
        try: rows.append({'X':a,'Y':b,**diagnostics(p[[a,b]].iloc[:cut])})
        except (ValueError,np.linalg.LinAlgError): rows.append({'X':a,'Y':b,'Engle-Granger p-value':1.})
    out=pd.DataFrame(rows).sort_values('Engle-Granger p-value',na_position='last').reset_index(drop=True); pv=out['Engle-Granger p-value'].fillna(1).to_numpy(); m=len(pv); out['Adjusted p-value (BY)']=np.minimum(1,np.minimum.accumulate((pv*m*np.sum(1/np.arange(1,m+1))/np.arange(1,m+1))[::-1])[::-1]); return out

def demo():
    rng=np.random.default_rng(42); n=1200; x=4.5+np.cumsum(rng.normal(0,.009,n)); e=np.zeros(n)
    for t in range(1,n): e[t]=.86*e[t-1]+rng.normal(0,.012)
    return pd.DataFrame({'DEMO_X':np.exp(x),'DEMO_Y':np.exp(.85*x+.7+e)},index=pd.bdate_range('2020-01-01',periods=n))


def benchmark_curves(prices,start,capital):
    p=clean(prices).loc[start:]; n=p/p.iloc[0]
    return pd.DataFrame({'Asset X buy & hold':n.iloc[:,0]*capital,
                         'Asset Y buy & hold':n.iloc[:,1]*capital,
                         '50/50 buy & hold':n.mean(axis=1)*capital,
                         'Cash (zero yield)':capital},index=p.index)


def reference_metrics(e,capital):
    r=e.pct_change().fillna(0); sd=r.std(ddof=1)
    peak=np.maximum.accumulate(np.r_[capital,e.to_numpy()])[1:]
    return {'Total return':e.iloc[-1]/capital-1,
            'Annualised return':(e.iloc[-1]/capital)**(252/len(e))-1,
            'Annualised volatility':sd*np.sqrt(252),
            'Sharpe (zero RF)':r.mean()/sd*np.sqrt(252) if sd>0 else np.nan,
            'Max drawdown':float((e/peak-1).min())}


def walk_forward(prices,c,folds=3):
    """Expanding training and disjoint tests; no optimisation; capital carries."""
    p=clean(prices); cut=int(len(p)*c.train_fraction)
    blocks=np.array_split(np.arange(cut,len(p)),folds)
    if min(map(len,blocks))<30: raise ValueError('Walk-forward needs at least 30 evaluation sessions per fold.')
    capital=c.capital; rows=[]; curves=[]
    for i,block in enumerate(blocks,1):
        start,end=int(block[0]),int(block[-1])+1
        cc=replace(c,capital=capital)
        l,_,t,_,_=backtest(p.iloc[:end],cc,cut_override=start)
        rows.append({'Fold':i,'Training end':p.index[start-1],'Test start':l.index[0],
                     'Test end':l.index[-1],**metrics(l,t,capital)})
        curves.append(l.Equity); capital=l.Equity.iloc[-1]
    return pd.DataFrame(rows),pd.concat(curves).rename('Walk-forward equity')


def cost_stress(prices,c):
    rows=[]
    for mult in (0.,1.,2.,3.):
        cc=replace(c,cost_bps=c.cost_bps*mult,borrow_pct=c.borrow_pct*mult)
        l,_,t,_,_=backtest(prices,cc)
        rows.append({'Cost multiple':mult,'Fee bps':cc.cost_bps,'Borrow %':cc.borrow_pct,**metrics(l,t,cc.capital)})
    return pd.DataFrame(rows)


def ranked_cointegration(ranking):
    """Stable ranking based exclusively on formation statistics."""
    return ranking.sort_values(['Adjusted p-value (BY)','Engle-Granger p-value','X','Y'],
                               na_position='last').reset_index(drop=True)


def history_sensitivity(prices,c,holdout_start,baseline_start):
    """Different formation lengths, identical holdout dates and starting capital."""
    p=clean(prices); boundary=pd.Timestamp(holdout_start)
    rows=[]
    for label,start in [('Original formation',pd.Timestamp(baseline_start))]+[
        (f'{y}-year formation',boundary-pd.DateOffset(years=y)) for y in (3,5,10)]:
        q=p.loc[start:]; cut=int((q.index<boundary).sum())
        try:
            if q.index[cut]!=boundary: raise ValueError('Holdout boundary unavailable.')
            l,_,t,d,_=backtest(q,c,cut_override=cut)
            rows.append({'Window':label,'Requested start':start,'Actual start':q.index[0],
                         'Training sessions':cut,'Holdout start':boundary,'Holdout end':l.index[-1],
                         'Engle-Granger p-value':d['Engle-Granger p-value'],
                         'Half-life (sessions)':d['Half-life (sessions)'],**metrics(l,t,c.capital),
                         'Status':'Full requested history' if q.index[0]<=start+pd.Timedelta(days=10) else 'Shorter available history'})
        except (ValueError,IndexError,np.linalg.LinAlgError) as exc:
            rows.append({'Window':label,'Requested start':start,'Status':str(exc)})
    return pd.DataFrame(rows)


def relationship_assessment(d,method):
    p=d.get('Engle-Granger p-value',np.nan)
    if not np.isfinite(p): status='Not estimable'
    elif p<.01: status='Evidence at 1%'
    elif p<.05: status='Evidence at 5%'
    elif p<.10: status='Weak evidence at 10%; not significant at 5%'
    else: status='Insufficient evidence at 5%'
    relevance={
        'Kalman Filter':'Static Engle–Granger is a diagnostic, not a direct test of the time-varying Kalman relationship. Check innovation stability, beta changes and holdout results.',
        'Rolling OLS':'A static test does not establish stability of rolling hedge estimates. Check regime changes and holdout performance.',
        'Fixed OLS':'A stationary fixed regression residual is central to this mean-reversion rationale; weak evidence is a material caution.',
        'OU spread':'Stationarity is central to the OU assumption. Weak evidence and unstable half-life warrant caution.',
        'Bollinger ratio':'Engle–Granger estimates a regression slope, whereas this rule uses a unit log-price ratio. A significant test would not itself establish ratio stationarity.',
        'Distance pairs (Gatev)':'Distance trading selects similar normalised price paths; cointegration is a supplementary diagnostic, not a formal entry requirement.'
    }.get(method,'Interpret in light of model assumptions.')
    return status,relevance
