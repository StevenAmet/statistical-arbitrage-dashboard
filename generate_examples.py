"""Generate the actual historical results used by the one-click examples.
Run from the repository root: python generate_examples.py
Yahoo Finance may restrict access. Failures are reported, never simulated.
"""
from pathlib import Path
from datetime import datetime, timezone
import math
import pandas as pd
from sa_release_26.presets import EXAMPLES, DISCOVERY
from sa_release_26.discovery import discover,criteria_text
from sa_release_26.source_studies import chan_example, CHAN_START, CHAN_END, chan_replication_check
from engine import backtest,metrics,benchmark_curves,reference_metrics,walk_forward,cost_stress,scan,ranked_cointegration,history_sensitivity
from sa_release_26.market_data import fetch_prices
from sa_release_26.research_ui import display

OUT=Path('examples/RESULTS.md')

def fmt(k,v):
    return display(k,v)

def run_example(ex):
    c=ex.config()
    p,unit=fetch_prices(ex.tickers,ex.start,ex.end)
    l,s,t,d,cut=backtest(p,c)
    m=metrics(l,t,c.capital)
    refs=benchmark_curves(p,cut,c.capital)
    b=reference_metrics(refs['50/50 buy & hold'],c.capital)
    stress=cost_stress(p,c)
    folds,wf=walk_forward(p,c,3)
    return dict(p=p,unit=unit,l=l,t=t,d=d,cut=cut,m=m,b=b,
                stress=stress,folds=folds,wf=wf)

def build():
    stamp=datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')
    header=['# Five worked examples — historical backtests','',
            f'Generated: {stamp}. Source: Yahoo Finance adjusted daily closes; exact presets from the application.',
            'No synthetic data is substituted. Figures are net of modelled transaction and borrowing costs, not recommendations or forecasts. Historical data can be revised by its provider.',
            '', 'All examples use 100,000 starting capital in USD, 60% chronological training, 40% holdout, 1× gross exposure, 5 bps per leg notional, 2% annual short borrow, next-common-close execution and compulsory final liquidation. Entry/exit thresholds are given per example.',
            '', '## Comparison', '',
            '| Example | Model | Net return | Annualised return | Sharpe (0 RF) | Max drawdown | Trades |',
            '|---|---|---:|---:|---:|---:|---:|']
    details=[]; failures=[]
    for ex in EXAMPLES:
        c=ex.config()
        section=[f'## {ex.title}','',ex.rationale,'',
                 f'**Configuration:** {ex.start} to {ex.end} (exclusive); {ex.method}; entry {c.entry:g}σ, exit {c.exit:g}σ, stop {c.stop:g}σ; 60-session lookback; maximum hold {c.max_hold} sessions.']
        try:
            r=run_example(ex); m=r['m']; d=r['d']; b=r['b']; l=r['l']
            header.append('| '+ ' | '.join([ex.title.replace('|','—'),ex.method,*[fmt(k,m[k]) for k in ['Total return','Annualised return','Sharpe (zero RF)','Max drawdown','Trades']]])+' |')
            section += ['',f'**Observed data:** {r["p"].index[0]:%Y-%m-%d} through {r["p"].index[-1]:%Y-%m-%d}; {len(r["p"]):,} common sessions; holdout begins {r["cut"]:%Y-%m-%d}.',
                        '', '| Performance metric | Strategy |', '|---|---:|']
            section += [f'| {k} | {fmt(k,v)} |' for k,v in m.items()]
            section += ['', '| Training diagnostic | Value |', '|---|---:|']
            section += [f'| {k} | {fmt(k,v)} |' for k,v in d.items()]
            pval=d['Engle-Granger p-value']; sharpe=m['Sharpe (zero RF)']; dd=m['Max drawdown']; n=m['Trades']; ret=m['Total return']
            evidence='rejects' if pval<.05 else 'does not reject'
            quality=('undefined' if not math.isfinite(sharpe) else 'negative' if sharpe<0 else 'modest' if sharpe<1 else 'strong' if sharpe<2 else 'very strong' if sharpe<3 else 'unusually high')
            recovery=1/(1+dd)-1 if -1<dd<0 else 0
            relative=ret-b['Total return']
            section += ['', '### Interpretation','',
                f'- **Profitability:** Net return of {ret:.2%} changes USD {c.capital:,.0f} to USD {l.Equity.iloc[-1]:,.2f}. The frictionless 50/50 buy-and-hold reference returned {b["Total return"]:.2%}; strategy minus reference is {relative*100:+.2f} percentage points. The exposures are not risk-matched.',
                f'- **Risk-adjusted return:** Sharpe {fmt("Sharpe (zero RF)",sharpe)} is {quality} by rough research conventions. Reference Sharpe: {fmt("Sharpe (zero RF)",b["Sharpe (zero RF)"])}. A Sharpe of 2 means two units of annualised arithmetic excess return per unit of annualised volatility; zero risk-free rate is assumed.',
                f'- **Downside risk:** Maximum drawdown {dd:.2%} implies {recovery:.2%} recovery to regain the previous equity peak.',
                f'- **Statistical relationship:** Training Engle–Granger p-value {pval:.5f} {evidence} the no-cointegration null at 5%. Correlation {d["Correlation (daily returns)"]:.2f} is not evidence of cointegration. Estimated half-life: {fmt("Half-life (sessions)",d["Half-life (sessions)"])} sessions (N/A if not estimable).',
                f'- **Trade evidence:** {n} closed trades; net win rate {fmt("Win rate",m["Win rate"])}; transaction fees USD {m["Trading costs"]:,.2f}; borrow costs USD {m["Borrow costs"]:,.2f}. '+('Fewer than 30 trades: interpret estimates cautiously.' if n<30 else 'Trade observations can be dependent; the count does not prove robustness.'),
                '', '### Cost sensitivity','', '| Cost multiple | Net return | Sharpe |','|---:|---:|---:|']
            for _,x in r['stress'].iterrows(): section.append(f'| {x["Cost multiple"]:g}× | {fmt("Total return",x["Total return"])} | {fmt("Sharpe (zero RF)",x["Sharpe (zero RF)"])} |')
            section += ['', '### Walk-forward validation','', '| Fold | Test start | Test end | Net return | Sharpe |','|---:|---|---|---:|---:|']
            for _,x in r['folds'].iterrows(): section.append(f'| {x["Fold"]} | {x["Test start"]:%Y-%m-%d} | {x["Test end"]:%Y-%m-%d} | {fmt("Total return",x["Total return"])} | {fmt("Sharpe (zero RF)",x["Sharpe (zero RF)"])} |')
            section += ['', f'Combined walk-forward return: {r["wf"].iloc[-1]/c.capital-1:.2%}. Each evaluation block is non-overlapping, starts flat and closes at its end; parameters are fixed, not optimised.']
            print(ex.id, 'success', fmt('Total return',ret), flush=True)
        except Exception as exc:
            header.append(f'| {ex.title.replace("|","—")} | {ex.method} | Unavailable | — | — | — | — |')
            reason=str(exc).replace('\n',' ').replace('|','/').replace('<','&lt;').replace('>','&gt;')
            section += ['',f'**Result unavailable:** {reason}. No invented figures or substitute prices. Retry the workflow or use the dashboard when market data is accessible.']
            failures.append(ex.id); print(ex.id,'failed',reason,flush=True)
        if 'r' in locals() and ex.id not in failures:
            section += ['', '### Training-history sensitivity (same holdout)', '']
            try:
                earlier=min(r['p'].index[0],r['cut']-pd.DateOffset(years=10))
                ext,unit=fetch_prices(ex.tickers,str(earlier.date()),ex.end)
                if unit!=r['unit']: raise ValueError('Quote currency changed.')
                ext=pd.concat([ext.loc[ext.index<r['p'].index[0]],r['p']]).sort_index()
                h=history_sensitivity(ext,c,r['cut'],r['p'].index[0])
                section += ['| Training window | Actual start | Training sessions | p-value | Net return | Sharpe | Status |','|---|---|---:|---:|---:|---:|---|']
                for _,x in h.iterrows():
                    actual=x.get('Actual start',pd.NaT)
                    section.append(f'| {x["Window"]} | {actual:%Y-%m-%d} | {x.get("Training sessions",0):g} | {fmt("Engle-Granger p-value",x.get("Engle-Granger p-value",float("nan")))} | {fmt("Total return",x.get("Total return",float("nan")))} | {fmt("Sharpe (zero RF)",x.get("Sharpe (zero RF)",float("nan")))} | {x["Status"]} |' if pd.notna(actual) else f'| {x["Window"]} | — | — | — | — | — | {x["Status"]} |')
                section += ['', 'All rows share the original holdout dates and parameters. Longer training can increase power or introduce obsolete regimes; this table is exploratory, not an optimisation.']
            except Exception as exc:
                section += [f'Extended history unavailable: {str(exc)}. Original backtest above remains valid.']
        details.extend(section+[''])
    section=['## 05 | Profitability-aware quantitative discovery','',DISCOVERY.rationale,'',
             '**Universe:** '+', '.join(DISCOVERY.tickers)+'. Fixed 2015–2024 dates.','',criteria_text()]
    try:
        p,unit=fetch_prices(DISCOVERY.tickers,DISCOVERY.start,DISCOVERY.end)
        c=DISCOVERY.config(); rank,pair,form,end=discover(p,c)
        section += ['',f'{len(rank)} pairs screened; {int(rank.Shortlisted.sum())} validation attempts; {int(rank.Eligible.sum())} pass all hurdles. Formation ends {p.index[form-1]:%Y-%m-%d}; validation ends {p.index[end-1]:%Y-%m-%d}; final test begins {p.index[end]:%Y-%m-%d}.',
                    '', '| Pair | Formation p | BY p | Validation return | Validation Sharpe | Double-cost return | Status |','|---|---:|---:|---:|---:|---:|---|']
        for _,x in rank.head(10).iterrows():
            section.append(f'| {x.X} / {x.Y} | {x["Engle-Granger p-value"]:.5f} | {x["Adjusted p-value (BY)"]:.5f} | {fmt("Total return",x["Validation return"])} | {fmt("Sharpe (zero RF)",x["Validation Sharpe"])} | {fmt("Total return",x["Double-cost return"])} | {x["Screen status"]} |')
        if pair is None:
            header.append('| 05 — Discovery | Rolling OLS | No eligible pair | — | — | — | — |')
            section += ['', 'No candidate qualifies. Rule holds zero-yield cash; no final-period winner is selected.']
        else:
            l,_,t,d,cut=backtest(p[list(pair)],c,cut_override=end); m=metrics(l,t,c.capital)
            header.append('| '+ ' | '.join(['05 — '+ ' / '.join(pair),c.method,*[fmt(k,m[k]) for k in ['Total return','Annualised return','Sharpe (zero RF)','Max drawdown','Trades']]])+' |')
            section += ['',f'**Locked pair:** {" / ".join(pair)}. Final holdout was not used for ranking.','', '| Final holdout metric | Value |','|---|---:|']+[f'| {k} | {fmt(k,v)} |' for k,v in m.items()]
            b=reference_metrics(benchmark_curves(p[list(pair)],cut,c.capital)['50/50 buy & hold'],c.capital)
            section += ['',f'Final net return {m["Total return"]:.2%} vs frictionless equal-weight reference {b["Total return"]:.2%}. '+('The locked candidate lost money or broke even in the final holdout; no substitute selected.' if m['Total return']<=0 else 'Positive historical holdout result, not a promise of future returns.')]
    except Exception as exc:
        header.append('| 05 — Discovery | Rolling OLS | Unavailable | — | — | — | — |')
        section += ['',f'Discovery unavailable: {str(exc)}. No substituted data.']; failures.append('discovery')
    details.extend(section+[''])
    end=['## Research limitations','',
         'These are independent adaptations. Chan’s original reported results and Gatev et al.’s published portfolio statistics are not results of this code. The Gatev preset uses a modern selected pair, not the paper’s historical CRSP universe. No margin calls, market impact, FX conversion, borrow availability or live execution are modelled. Repeatedly examining the same holdout is not genuine new out-of-sample evidence. See the project README for methodology.',
         '', 'Reproduce: run **python generate_examples.py** from the repository root after installing requirements.']
    OUT.parent.mkdir(exist_ok=True)
    source_notes=['## Original publication studies (separate from modern adaptations)','', '### Chan (2013), Example 3.3', '', 'EWA/EWC, 26 April 2006–9 April 2012; price levels, delta 0.0001, measurement variance 0.001, zero initial state and covariance, entry and exit at the corresponding ±1 forecast-SD boundary, previous-close positions, gross-notional daily return denominator and no transaction/borrow costs. No 60/40 holdout. Published APR 26.2%, Sharpe 2.4 (rounded).']
    try:
        p,_=fetch_prices(('EWA','EWC'),CHAN_START,CHAN_END)
        frame,m=chan_example(p)
        source_notes += ['',f'**Calculated original-method comparison using Yahoo adjusted prices:** APR {m["APR"]:.2%}; Sharpe {m["Sharpe"]:.2f}; total return {m["Total return"]:.2%}; {len(frame)} observed sessions. Not an original-data verification: fixed noise variance is sensitive to data vintage and price scale. The app accepts the author’s companion MAT file for a data-vintage match.']
    except Exception as exc:
        source_notes += ['',f'Calculated original-method result unavailable: {exc}.']
    source_notes += ['', '### Chan data-convention verification', '', 'Published script prints APR 26.2252%, Sharpe 2.361162. No calibration to the target is performed.', '', '| Data convention | APR | Sharpe | Sessions | APR gap (pp) |','|---|---:|---:|---:|---:|']
    for adjusted in (True,False):
        try:
            p,_=fetch_prices(('EWA','EWC'),CHAN_START,CHAN_END,adjusted=adjusted)
            _,m=chan_example(p); audit=chan_replication_check(p,m)
            source_notes.append(f'| Yahoo {"adjusted" if adjusted else "unadjusted close"} | {m["APR"]:.2%} | {m["Sharpe"]:.4f} | {audit["sessions"]} | {audit["apr_gap_pp"]:+.3f} |')
        except Exception as exc:
            source_notes.append(f'| Yahoo {"adjusted" if adjusted else "unadjusted close"} | Unavailable | — | — | — |')
    source_notes += ['', 'Exact original-data verification still requires inputData_ETF.mat from the author/publisher. No third-party data vintage is asserted to be original.', '', '### Gatev et al. (2006)', '', 'The inaccessible historical Figure 1 is retired from the main dashboard. The modern KO/PEP example above applies a distance-inspired risk-managed rule to available prices and is not the original paper’s result.', '']
    OUT.write_text('\n'.join(header+['']+details+source_notes+end)+'\n',encoding='utf-8')
    return failures

if __name__=='__main__':
    failed=build()
    if failed: print('Unavailable examples: '+', '.join(failed),flush=True)
