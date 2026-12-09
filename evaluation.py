import time
LICENSES={'apache-2.0','mit','bsd-3-clause','bsd-2-clause'}
def evaluate(s):
    t=time.perf_counter(); rows=s.get('shortlist',[]); models={m['id']:m for m in s.get('models',[])}
    ids=[r.get('id') for r in rows]; valid=[i for i in ids if i in models]; compliant=[i for i in valid if not s['strict'] or models[i].get('verification',{}).get('license') in LICENSES]
    passed=len(ids)==len(set(ids))==len(compliant) and len(ids)<=5 and (bool(ids) or not models)
    q={'passed':passed,'valid_id_rate':len(valid)/len(ids) if ids else None,'license_compliance':len(compliant)/len(ids) if ids else None,'duplicates':len(ids)-len(set(ids)),'count':len(ids)}
    return {'quality':q,'metrics':[{'agent':'Evaluation','seconds':time.perf_counter()-t}]}
def heal(s):
    t=time.perf_counter(); seen=set(); rows=[]
    for m in s.get('models',[]):
        if m['id'] in seen or (s['strict'] and m.get('verification',{}).get('license') not in LICENSES):continue
        seen.add(m['id']); rows.append({'id':m['id'],'reason':'Recovery: eligible candidate selected by deterministic ranking.'})
    return {'shortlist':rows[:5],'healed':True,'metrics':[{'agent':'Self-healing','seconds':time.perf_counter()-t}]}
def ranking_metrics(predicted,relevant,k=5):
    import math
    p=list(dict.fromkeys(predicted))[:k]; r=set(relevant); hits=[int(x in r) for x in p]; dcg=sum(h/math.log2(i+2) for i,h in enumerate(hits)); ideal=sum(1/math.log2(i+2) for i in range(min(k,len(r))))
    return {'precision_at_k':sum(hits)/k,'recall_at_k':sum(hits)/len(r) if r else None,'ndcg_at_k':dcg/ideal if ideal else None,'mrr':next((1/(i+1) for i,h in enumerate(hits) if h),0)}
