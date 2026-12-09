from evaluation import evaluate,heal,ranking_metrics
def test_recovery():
    s={'strict':True,'models':[{'id':'a','verification':{'license':'mit'}}],'shortlist':[{'id':'bad'}]}
    assert not evaluate(s)['quality']['passed']; s.update(heal(s)); assert evaluate(s)['quality']['passed']
def test_metrics():
    assert ranking_metrics(['a'],['a'],1)['ndcg_at_k']==1
