# import os, threading, time
# import telemetry
# from observability import trace
# from pathlib import Path
# from fastapi import FastAPI, HTTPException, Request
# from fastapi.staticfiles import StaticFiles
# from pydantic import BaseModel, Field, ConfigDict
# from engine import workflow
# from security import Budget
# import httpx
# app=FastAPI(title='ASTRA AI')
# budget=Budget(global_daily=int(os.getenv('DEMO_DAILY_REQUESTS','40')))
# slots=threading.BoundedSemaphore(2)
# class Query(BaseModel):
#     model_config=ConfigDict(extra='forbid')
#     task:str=Field(min_length=3,max_length=2000)
#     strict:bool=True
#     free_only:bool=False
#     tools_only:bool=False
#     input_tokens:int=Field(default=1000,ge=1,le=2000000)
#     output_tokens:int=Field(default=500,ge=1,le=2000000)
#     min_context:int=Field(default=0,ge=0,le=4000000)
#     max_cost:float|None=Field(default=None,ge=0,le=10000,allow_inf_nan=False)
# @app.get('/health')
# def health():return {'status':'ok'}
# @app.post('/api/recommend')
# def recommend(q:Query,request:Request):
#     if not slots.acquire(blocking=False):raise HTTPException(429,'Busy; try again shortly.')
#     start=time.perf_counter()
#     try:
#         if not budget.admit(request.client.host if request.client else 'unknown'):raise HTTPException(429,'Demo request limit reached.')
#         key=os.getenv('GROQ_API_KEY','');router=''
#         if key:
#             try:
#                 r=httpx.get('https://api.groq.com/openai/v1/models',headers={'Authorization':'Bearer '+key},timeout=10);r.raise_for_status()
#                 ids=[m['id'] for m in r.json()['data'] if m.get('active',True)]
#                 router=next((x for x in ('openai/gpt-oss-20b','openai/gpt-oss-120b') if x in ids),'')
#             except Exception:pass
#         with trace():
#             out=workflow.invoke({'task':q.task,'key':key,'router':router,'strict':q.strict,'constraints':q.model_dump(exclude={'task','strict'}),'metrics':[]})
#         rid=telemetry.record(out,time.perf_counter()-start)
#         return {**{k:out[k] for k in ('results','metrics','usage','quality')},'healed':out.get('healed',False),'run_id':rid}
#     except HTTPException:raise
#     except Exception as e:
#         telemetry.record_failure(time.perf_counter()-start)
#         raise HTTPException(502,detail=f'Pipeline failed ({type(e).__name__}). Check provider availability.') from None
#     finally:slots.release()
# class Feedback(BaseModel):
#     run_id:str=Field(pattern=r'^[a-f0-9]{32}$')
#     value:int=Field(ge=0,le=1)
# @app.get('/api/summary')
# def summary():return telemetry.summary()
# @app.get('/api/metrics')
# def metrics():return telemetry.history()
# @app.post('/api/feedback')
# def feedback(q:Feedback):
#     if not telemetry.feedback(q.run_id,q.value):raise HTTPException(409,'Unknown run or feedback already recorded')
#     return {'status':'ok'}
# app.mount('/',StaticFiles(directory=Path(__file__).parent/'static',html=True),name='web')






import os
import threading
import time
import logging
import httpx
import telemetry

from observability import trace
from pathlib import Path
from fastapi import FastAPI, HTTPException, Request
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, ConfigDict
from engine import workflow
from security import Budget


# Application configuration
app = FastAPI(title="ASTRA AI")

logger = logging.getLogger("uvicorn.error")

budget = Budget(
    global_daily=int(os.getenv("DEMO_DAILY_REQUESTS", "40"))
)

slots = threading.BoundedSemaphore(2)


# Request schema
class Query(BaseModel):
    model_config = ConfigDict(extra="forbid")

    task: str = Field(min_length=3, max_length=2000)
    strict: bool = True
    free_only: bool = False
    tools_only: bool = False

    input_tokens: int = Field(
        default=1000, ge=1, le=2000000
    )

    output_tokens: int = Field(
        default=500, ge=1, le=2000000
    )

    min_context: int = Field(
        default=0, ge=0, le=4000000
    )

    max_cost: float | None = Field(
        default=None,
        ge=0,
        le=10000,
        allow_inf_nan=False
    )


# Health check
@app.get("/health")
def health():
    return {"status": "ok"}


# Recommendation endpoint
@app.post("/api/recommend")
def recommend(q: Query, request: Request):

    if not slots.acquire(blocking=False):
        raise HTTPException(
            429, "Busy; try again shortly."
        )

    start = time.perf_counter()

    try:
        client_host = (
            request.client.host
            if request.client
            else "unknown"
        )

        if not budget.admit(client_host):
            raise HTTPException(
                429, "Demo request limit reached."
            )

        key = os.getenv("GROQ_API_KEY", "")
        router = ""

        # Discover available Groq models
        if key:
            try:
                r = httpx.get(
                    "https://api.groq.com/openai/v1/models",
                    headers={
                        "Authorization": "Bearer " + key
                    },
                    timeout=10
                )

                r.raise_for_status()

                ids = [
                    m["id"]
                    for m in r.json()["data"]
                    if m.get("active", True)
                ]

                router = next(
                    (
                        model
                        for model in (
                            "openai/gpt-oss-20b",
                            "openai/gpt-oss-120b"
                        )
                        if model in ids
                    ),
                    ""
                )

                logger.info(
                    "Selected Groq router: %s",
                    router or "Fallback mode"
                )

            except Exception as e:
                logger.warning(
                    "Groq model discovery failed: %s",
                    type(e).__name__
                )

        # Execute LangGraph workflow
        with trace():
            out = workflow.invoke({
                "task": q.task,
                "key": key,
                "router": router,
                "strict": q.strict,
                "constraints": q.model_dump(
                    exclude={"task", "strict"}
                ),
                "metrics": []
            })

        # Record execution metrics
        rid = telemetry.record(
            out,
            time.perf_counter() - start
        )

        return {
            **{
                k: out[k]
                for k in (
                    "results",
                    "metrics",
                    "usage",
                    "quality"
                )
            },
            "healed": out.get("healed", False),
            "run_id": rid
        }

    except HTTPException:
        raise

    except Exception as e:

        # Log the actual traceback on the server
        logger.exception(
            "ASTRA recommendation pipeline failed"
        )

        try:
            telemetry.record_failure(
                time.perf_counter() - start
            )
        except Exception:
            logger.exception(
                "Failed to record pipeline failure"
            )

        # Do not expose internal traceback to visitors
        raise HTTPException(
            status_code=502,
            detail=f"Pipeline failed ({type(e).__name__})."
        ) from None

    finally:
        slots.release()


# Feedback schema
class Feedback(BaseModel):
    run_id: str = Field(pattern=r"^[a-f0-9]{32}$")
    value: int = Field(ge=0, le=1)


# Analytics summary
@app.get("/api/summary")
def summary():
    return telemetry.summary()


# Execution history
@app.get("/api/metrics")
def metrics():
    return telemetry.history()


# User feedback
@app.post("/api/feedback")
def feedback(q: Feedback):

    if not telemetry.feedback(q.run_id, q.value):
        raise HTTPException(
            409,
            "Unknown run or feedback already recorded"
        )

    return {"status": "ok"}


# Frontend
app.mount(
    "/",
    StaticFiles(
        directory=Path(__file__).parent / "static",
        html=True
    ),
    name="web"
)
