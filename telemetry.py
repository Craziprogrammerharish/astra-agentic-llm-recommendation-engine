import os,sqlite3,time,uuid,json
from pathlib import Path
DB=Path(os.getenv('ASTRA_DB','data/metrics.sqlite3'))
def connect():
    DB.parent.mkdir(parents=True,exist_ok=True); c=sqlite3.connect(DB,timeout=10); c.execute('CREATE TABLE IF NOT EXISTS runs(id TEXT PRIMARY KEY, ts REAL, seconds REAL, tokens INTEGER, passed INTEGER, healed INTEGER, fallback INTEGER, feedback INTEGER)'); return c
def record(out,seconds):
    rid=uuid.uuid4().hex
    with connect() as c:c.execute('INSERT INTO runs VALUES(?,?,?,?,?,?,?,NULL)',(rid,time.time(),seconds,out.get('usage',{}).get('total_tokens'),int(bool(out.get('results')) and out['quality']['passed']),int(out.get('healed',False)),int(any(m.get('fallback') for m in out['metrics']))))
    return rid
def history():
    with connect() as c:
        rows=c.execute('SELECT seconds,tokens,passed,healed,fallback,feedback FROM runs ORDER BY ts DESC LIMIT 100').fetchall()
    return [dict(zip(('seconds','tokens','passed','healed','fallback','feedback'),r)) for r in reversed(rows)]
def feedback(rid,value):
    with connect() as c:return c.execute('UPDATE runs SET feedback=? WHERE id=? AND feedback IS NULL',(value,rid)).rowcount

def record_failure(seconds):
    with connect() as c:c.execute('INSERT INTO runs VALUES(?,?,?,?,?,?,?,NULL)',(uuid.uuid4().hex,time.time(),seconds,None,0,0,0))

def summary():
    rows=history(); n=len(rows); lat=sorted(x['seconds'] for x in rows); votes=[x['feedback'] for x in rows if x['feedback'] is not None]; tokens=[x['tokens'] for x in rows if x['tokens'] is not None]
    import math
    return {'runs':n,'success_rate':sum(x['passed'] for x in rows)/n if n else None,'fallback_rate':sum(x['fallback'] for x in rows)/n if n else None,'healed_runs':sum(x['healed'] for x in rows),'p50_seconds':lat[math.ceil(n*.5)-1] if n else None,'p95_seconds':lat[math.ceil(n*.95)-1] if n else None,'observed_tokens':sum(tokens) if tokens else None,'token_samples':len(tokens),'acceptance_rate':sum(votes)/len(votes) if votes else None,'feedback_count':len(votes)}
