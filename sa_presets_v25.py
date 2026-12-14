"""Fixed research examples shared by the UI and the report generator."""
from dataclasses import dataclass
from datetime import date
from sa_engine_v24 import Config

@dataclass(frozen=True)
class Example:
    id:str
    title:str
    tickers:tuple
    start:str
    end:str
    method:str
    rationale:str
    entry:float=2.
    exit:float=.25
    def config(self):
        return Config(method=self.method,window=60,entry=self.entry,exit=self.exit,
                      stop=4.,delta=.0001,capital=100000.,gross=1.,cost_bps=5.,
                      borrow_pct=2.,train_fraction=.6,max_hold=40)
    def widget_values(self):
        c=self.config()
        return dict(research_mode='Pairs Trading Lab',data_source='Yahoo Finance',
                    symbols_lab=list(self.tickers),start_date=date.fromisoformat(self.start),
                    end_date=date.fromisoformat(self.end),model=c.method,lookback=c.window,
                    entry_z=c.entry,exit_z=c.exit,stop_z=c.stop,kalman_delta=c.delta,
                    initial_capital=c.capital,gross_exposure=c.gross,fee_bps=c.cost_bps,
                    borrow_rate=c.borrow_pct,training_fraction=c.train_fraction,
                    max_holding=c.max_hold,compare_models=True)

EXAMPLES=(
    Example('tech','01 | META / AAPL',('META','AAPL'),'2020-01-01','2025-01-01',
            'Rolling OLS','Two large US technology companies with shared sector exposure but different business drivers. A useful test of whether correlation is enough to produce a stable spread.'),
    Example('etf','02 | SPY / QQQ',('SPY','QQQ'),'2020-01-01','2025-01-01',
            'Bollinger ratio','Two overlapping US equity ETFs. QQQ is more technology-oriented than SPY; persistent sector trends can prevent ratio convergence.'),
    Example('chan','03 | Chan: EWA / EWC',('EWA','EWC'),'2006-04-26','2012-04-10',
            'Kalman Filter','The Australia and Canada ETF pair from Chan (2013), Example 3.3, using the original historical interval. This is a separate log-price, cost-inclusive holdout implementation, not a replication of the book’s raw-price MATLAB example.',1.,0.),
    Example('gatev','04 | Gatev-inspired: KO / PEP',('KO','PEP'),'2020-01-01','2025-01-01',
            'Distance pairs (Gatev)','A modern consumer-staples illustration of Gatev, Goetzmann and Rouwenhorst (2006). KO/PEP is our selected example, not a claim that the original study used this particular pair. The rule uses normalised price divergence, frozen formation volatility and equal-dollar legs.'),
)

# Fixed, present-day-selected universe; no claim of historical constituent membership.
DISCOVERY=Example('discovery','05 | Quantitative pair discovery',
    ('KO','PEP','JPM','BAC','WFC','C','GS','MS','XOM','CVX','COP','SLB','V','MA','HD','LOW','MCD','SBUX','PG','WMT'),
    '2015-01-01','2025-01-01','Rolling OLS',
    'Scan 20 established USD equities (190 pairs), screen formation statistics, validate up to 40 candidates on a separate development period, and lock the strongest qualifying candidate before final testing. This fixed contemporary universe has survivorship/selection bias.')
