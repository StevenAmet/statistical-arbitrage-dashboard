
import numpy as np
import pandas as pd
from engine import Config,demo,history_sensitivity,ranked_cointegration,relationship_assessment

def test_history_sensitivity_same_holdout():
    p=demo(); boundary=p.index[720]
    r=history_sensitivity(p,Config(),boundary,p.index[0])
    valid=r[r['Holdout start'].notna()]
    assert len(valid)==4
    assert (valid['Holdout start']==boundary).all()
    assert (valid['Holdout end']==p.index[-1]).all()
    assert (valid['Training sessions']>=80).all()

def test_ranking_tie_break_and_assessment():
    t=pd.DataFrame({'X':['A','B'],'Y':['C','D'],'Adjusted p-value (BY)':[.1,.1],'Engle-Granger p-value':[.04,.02]})
    assert ranked_cointegration(t).iloc[0].X=='B'
    assert 'Weak' in relationship_assessment({'Engle-Granger p-value':.096},'Kalman Filter')[0]
    assert 'supplementary' in relationship_assessment({'Engle-Granger p-value':.6},'Distance pairs (Gatev)')[1]
