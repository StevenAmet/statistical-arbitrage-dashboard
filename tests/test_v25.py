import numpy as np
import pandas as pd
from sa_engine_v24 import Config,demo
from sa_discovery_v25 import discover
from source_studies import chan_example,chan_replication_check

def test_discovery_ignores_final_holdout():
    p=demo(); rng=np.random.default_rng(42)
    p['Z']=p.DEMO_X*np.exp(rng.normal(0,.01,len(p)))
    a,pair,f,e=discover(p,Config())
    changed=p.copy(); changed.iloc[e:,1]*=1.5
    b,pair2,f2,e2=discover(changed,Config())
    pd.testing.assert_frame_equal(a,b)
    assert (pair,f,e)==(pair2,f2,e2)
    if pair:
        x=a.iloc[0]
        assert x.Eligible and x['Validation return']>0 and x['Double-cost return']>0

def test_chan_replication_audit_not_false_match():
    p=demo().iloc[:500].copy(); p.index=pd.bdate_range('2006-04-26',periods=len(p)); p.columns=['EWA','EWC']
    _,m=chan_example(p); a=chan_replication_check(p,m)
    assert not a['complete_window'] and not a['matches_printed_reference']
    assert len(a['sha256'])==64
