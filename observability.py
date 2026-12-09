"""Optional Langfuse v3 tracing; never transmit task text, secrets or model reasons."""
import os, logging
from contextvars import ContextVar
from contextlib import contextmanager
active=ContextVar('astra_trace',default=None)
client=None
if os.getenv('LANGFUSE_PUBLIC_KEY') and os.getenv('LANGFUSE_SECRET_KEY'):
    try:
        from langfuse import get_client
        client=get_client()
    except Exception: logging.warning('Langfuse initialization failed')
@contextmanager
def trace():
    if client is None:
        yield; return
    try:
        span=client.start_span(name='astra.recommend')
    except Exception:
        yield; return
    token=active.set(span)
    try:
        yield
    except Exception:
        try: span.update(level='ERROR',status_message='Pipeline failure')
        except Exception: pass
        raise
    finally:
        active.reset(token)
        try: span.end()
        except Exception: pass

def instrument(name,fn):
    def wrapped(state):
        parent=active.get(); span=None
        if parent:
            try: span=parent.start_observation(name=name,as_type='generation' if name=='rank' else 'span')
            except Exception: pass
        try:
            out=fn(state)
            if span:
                try:
                    if name=='rank':
                        u=out.get('usage',{}); span.update(model=state.get('router') or 'fallback',usage_details={k:int(u[v]) for k,v in [('input','prompt_tokens'),('output','completion_tokens'),('total','total_tokens')] if u.get(v) is not None})
                    else: span.update(output={'completed':True})
                except Exception: pass
            return out
        except Exception:
            if span:
                try: span.update(level='ERROR',status_message='Node failed')
                except Exception: pass
            raise
        finally:
            if span:
                try: span.end()
                except Exception: pass
    return wrapped
