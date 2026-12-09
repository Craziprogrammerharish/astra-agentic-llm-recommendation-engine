---
title: ASTRA AI
sdk: docker
app_port: 7860
---
# ASTRA AI
HARISH — GEN AI ENGINEER | FDE | PROGRAMMER

Open-source-ready model discovery dashboard using FastAPI, LangGraph and MCP. No visitor API keys or local models required. License metadata filtering does not prove full open-source AI compliance.

## Local Docker
Copy `.env.example` to `.env`, set GROQ_API_KEY privately (optional), then `docker compose up --build`. Open http://localhost:7860. Without a key, keyword fallback is available. Docker Compose loads .env; plain Python does not.

## Local Python (PowerShell)
```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:GROQ_API_KEY = Read-Host 'Groq key (optional)'
.\.venv\Scripts\python.exe -m uvicorn app:app --host 127.0.0.1 --port 7860
```
## Publish
Create an empty public GitHub repository and push this folder (never .env). Create a Docker Hugging Face Space, add GROQ_API_KEY as a Space secret, and push the same source to its repository. The Space README metadata specifies port 7860. Hosting availability and costs depend on the platform. No deployment is performed by this archive.

## Design
[HLD](docs/SYSTEM_DESIGN.md) · [LLD](docs/LLD.md) · [Workflow](docs/WORKFLOW.md) · [Prompts](docs/PROMPTS.md) · [Security](docs/SECURITY.md)

## Limitations
Request limits are in memory and not a hard billing cap. No live benchmark integration, persistent sessions, or verified billing. Router selection uses two preferred model IDs from the live catalog. No automatic retry across routers. Live provider and Docker testing required. MIT license applies to project code only, not external models.

## V2 evaluation and recovery
Six graph nodes: discovery, preparation, ranking, evaluation, healing, finish. Evaluation checks IDs, uniqueness and license compliance; one deterministic repair pass is allowed. No extra LLM call for repair. Existing router fallback remains. SQLite stores anonymous successful pipeline runs and one feedback vote per run; failures before graph completion are not recorded. Local Docker uses a named volume; cloud persistence depends on hosting storage. Dashboard uses native browser bars, not an external chart dependency. Offline ranking metric functions require human-labelled relevance sets; no benchmark claims. Feedback is collected but not automatically used for training. No Langfuse or Neo4j integration in this release.

## Observability and evaluation
The local dashboard reports the latest 100 admitted pipeline runs (including pipeline exceptions), observed tokens, latency percentiles, success, fallback and feedback. Rate-limited requests are excluded. Langfuse v3 is optional: set LANGFUSE_PUBLIC_KEY, LANGFUSE_SECRET_KEY and LANGFUSE_BASE_URL in .env or deployment secrets. Traces contain node names, status and router usage, not user task text. SDK delivery is best effort. The local dashboard works without Langfuse.
Offline evaluation: create JSONL with one object per case containing `predicted` (ranked model IDs) and `relevant` (human-labelled relevant model IDs). Run `python evaluate_offline.py labels.jsonl`. Optional MLflow experiment tracking: `pip install -r requirements-eval.txt`, then `python evaluate_offline.py labels.jsonl --mlflow` and `mlflow ui`. No labelled dataset or actual fine-tuning is claimed. Router billing and account quota are not inferred from catalog prices.

## V4 — recommendation workspace
Hard filters: zero published token price, maximum estimated token charge, context size and tool calling. Results include published input/output prices, estimated request cost, context/output limits, model ID, publisher namespace, catalog description, modalities, supported parameters, optional upstream parameter count/architecture, repository access flag, source links and catalog retrieval time. Unknown metadata is not fabricated. See `docs/SYSTEM_DESIGN.md` and `docs/LLD.md`. Existing Langfuse and optional offline MLflow integrations retained. No Neo4j, RAG or fine-tuning dependency. Free token pricing does not guarantee unlimited free usage.
