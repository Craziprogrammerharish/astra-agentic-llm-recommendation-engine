import httpx
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor

def discover():
    r=httpx.get('https://openrouter.ai/api/v1/models',timeout=30); r.raise_for_status()
    return [dict(m,retrieved_at=datetime.now(timezone.utc).isoformat()) for m in r.json()['data']]

def license_info(model):
    repo=model.get('hugging_face_id')
    if not repo: return {'license':'unknown','url':'','error':'No upstream repository ID'}
    url='https://huggingface.co/'+repo
    try:
        r=httpx.get('https://huggingface.co/api/models/'+repo,timeout=10,follow_redirects=True); r.raise_for_status()
        data=r.json(); license=(data.get('cardData') or {}).get('license')
        if not license: license=next((t.split(':',1)[1] for t in data.get('tags',[]) if t.startswith('license:')),'unknown')
        return {'license':license,'url':url,'error':None,'parameters':(data.get('safetensors') or {}).get('total'),'architecture':(data.get('config') or {}).get('architectures'),'gated':data.get('gated')}
    except Exception as e: return {'license':'unknown','url':url,'error':str(e)}

def verify_batch(models):
    with ThreadPoolExecutor(max_workers=8) as pool:
        return {m['id']:v for m,v in zip(models,pool.map(license_info,models))}
