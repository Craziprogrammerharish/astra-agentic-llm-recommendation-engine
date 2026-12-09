"""Catalog-grounded constraints and pricing; no invented benchmark scores."""
import math
from datetime import datetime, timezone

def number(v):
    try:
        n=float(v)
        return n if math.isfinite(n) and n>=0 else None
    except (TypeError,ValueError): return None

def price(m,k): return number((m.get('pricing') or {}).get(k))
def estimate(m,c):
    a,b=price(m,'prompt'),price(m,'completion')
    return None if a is None or b is None else a*c.get('input_tokens',1000)+b*c.get('output_tokens',500)
def eligible(m,c):
    a,b=price(m,'prompt'),price(m,'completion'); cost=estimate(m,c)
    if c.get('free_only') and (a!=0 or b!=0): return False
    if c.get('max_cost') is not None and (cost is None or cost>c['max_cost']): return False
    required=max(c.get('min_context',0),c.get('input_tokens',1000)+c.get('output_tokens',500))
    ctx=number(m.get('context_length')); out=number((m.get('top_provider') or {}).get('max_completion_tokens'))
    if ctx is None or ctx<required: return False
    if out is not None and out<c.get('output_tokens',500): return False
    if c.get('tools_only') and 'tools' not in (m.get('supported_parameters') or []): return False
    return True

def details(m,c):
    v=m.get('verification') or {}; arch=m.get('architecture') or {}; a,b=price(m,'prompt'),price(m,'completion')
    return {'publisher_namespace':m['id'].split('/')[0], 'description':m.get('description'), 'input_modalities':arch.get('input_modalities'), 'output_modalities':arch.get('output_modalities'), 'supported_parameters':m.get('supported_parameters'), 'parameters':v.get('parameters'), 'architecture':v.get('architecture'), 'estimated_request_usd':estimate(m,c), 'free_token_pricing':a==0 and b==0, 'hosting':'OpenRouter catalog', 'weights_repository':v.get('url'), 'repository_gated':v.get('gated'), 'metadata_retrieved_at':m.get('retrieved_at'), 'pricing_note':'Published token charges only; other fees, quotas and provider availability may differ.', 'limitations':'Suitability is inferred from metadata, not measured task performance. Unknown output limits must be checked before deployment.'}
