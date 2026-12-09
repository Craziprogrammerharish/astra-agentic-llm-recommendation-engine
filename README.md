# ASTRA AI

An agentic LLM recommendation engine for task-aware model discovery,
constraint-based selection, and inference cost estimation.

[![CI](https://github.com/Craziprogrammerharish/astra-agentic-llm-recommendation-engine/actions/workflows/ci.yml/badge.svg)](https://github.com/Craziprogrammerharish/astra-agentic-llm-recommendation-engine/actions)
[![Python](https://img.shields.io/badge/Python-3.11-blue)](https://www.python.org/)
[![License](https://img.shields.io/github/license/Craziprogrammerharish/astra-agentic-llm-recommendation-engine)](LICENSE)

**[Live demo](https://astra-agentic-llm-recommendation-engine.onrender.com/)** |
**[System design](docs/SYSTEM_DESIGN.md)** |
**[Quickstart](#quickstart)**

## Overview

ASTRA AI helps developers identify suitable language models based on
task requirements, licensing, inference pricing, context length,
and tool-calling capabilities.

The system combines live model discovery, deterministic filtering,
metadata verification, and LLM-assisted ranking through a LangGraph
workflow with MCP-based tool integration.

The public demo requires neither visitor API credentials nor local
model downloads.

## Features

- Live model discovery through OpenRouter.
- Model metadata and license verification through Hugging Face.
- Task-aware ranking using Groq-hosted LLM inference.
- Constraint-based filtering and inference cost estimation.
- Structured output validation, deterministic fallback, and recovery.
- Agent-level telemetry, token monitoring, and user feedback.
- Optional Langfuse tracing and MLflow experiment tracking.
- JSON export and REST API access.

## Architecture

```mermaid
flowchart TD
    U[Web Interface] --> A[FastAPI]
    A --> D[Discovery]
    D --> P[Preparation and Verification]
    P --> R[LLM Ranking]
    R --> E{Evaluation}
    E -->|Pass| F[Finish]
    E -->|First Failure| H[Recovery]
    H --> E
    E -->|Failure After Recovery| F
    F --> A

    D -. MCP .-> O[OpenRouter]
    P -. MCP .-> HF[Hugging Face]
    R -.-> G[Groq]
    A --> DB[(SQLite)]
    R -. Optional .-> LF[Langfuse]
```

The workflow consists of six LangGraph nodes. Ranking is LLM-powered;
the remaining nodes use deterministic logic and external tools.

### Design decisions

| Component | Rationale |
|---|---|
| LangGraph | Explicit state management and conditional execution |
| MCP | Decoupled tool integration |
| Hybrid ranking | Deterministic constraints before LLM inference |
| Hosted inference | No local GPU or model download requirements |
| Deterministic recovery | Bounded recovery without repeated LLM calls |
| SQLite | Lightweight telemetry persistence |
| FastAPI | Typed request validation and API delivery |
| Docker | Reproducible deployment |

## Performance

Observed during the first successful cloud execution on
December 9, 2026.

| Metric | Result |
|---|---:|
| Models discovered | 476 |
| Recommendations | 5 |
| Router tokens | 2,708 |
| End-to-end latency | 16.4 s |
| Discovery | 7.01 s |
| Verification | 7.99 s |
| LLM ranking | 0.95 s |
| Valid model IDs | 100% |
| License allowlist compliance | 100% |
| Duplicate recommendations | 0 |
| Fallback | Not required |
| Automated tests | 8/8 passed |

These results represent a single cloud execution, not a
sustained performance or recommendation accuracy benchmark.

Discovery and verification account for most of the observed latency.

## Evaluation and observability

Online evaluation validates model identities, license compliance,
duplicate recommendations, and structural correctness.

Offline ranking evaluation supports Precision@K, Recall@K, MRR,
and NDCG, with optional MLflow experiment tracking.

Application telemetry includes:

- Node-level latency and router token consumption.
- Success, fallback, and recovery rates.
- P50 and P95 latency.
- User feedback and acceptance rate.

Langfuse tracing was verified locally. MLflow integration was
verified using synthetic evaluation cases.

Public cloud tracing is disabled pending privacy and quota review.

## Quickstart

### Prerequisites

- Docker and Docker Compose
- Groq API key

### Installation

```bash
git clone https://github.com/Craziprogrammerharish/astra-agentic-llm-recommendation-engine.git

cd astra-agentic-llm-recommendation-engine
```

Create `.env` from `.env.example` and configure:

```dotenv
GROQ_API_KEY=your_groq_api_key
DEMO_DAILY_REQUESTS=1111
LANGSMITH_TRACING=false
```

Start the application:

```bash
docker compose up --build -d
```

Open http://localhost:7860.

### Testing

```bash
python -m pip install -r requirements.txt
python -m pip install pytest
python -m pytest -v
```

### Offline evaluation

```bash
python -m pip install -r requirements-eval.txt
python evaluate_offline.py labels.jsonl --mlflow --k 5
```

The evaluation dataset must contain predicted and relevant model IDs.

## API

| Method | Endpoint |
|---|---|
| GET | `/health` |
| POST | `/api/recommend` |
| GET | `/api/summary` |
| GET | `/api/metrics` |
| POST | `/api/feedback` |

Example recommendation request:

```json
{
  "task": "Recommend models for agentic AI and Python coding",
  "strict": true,
  "free_only": true,
  "tools_only": true,
  "input_tokens": 1000,
  "output_tokens": 500,
  "min_context": 32000
}
```

Interactive API documentation: http://localhost:7860/docs

## Technology stack

Python, FastAPI, LangGraph, MCP, Groq, OpenRouter, Hugging Face,
SQLite, Langfuse, MLflow, Pytest, Docker, GitHub Actions, and Render.

## Documentation

- [System design](docs/SYSTEM_DESIGN.md)
- [Low-level design](docs/LLD.md)
- [Workflow](docs/WORKFLOW.md)
- [Prompt engineering](docs/PROMPTS.md)
- [Security](docs/SECURITY.md)

## Deployment

ASTRA AI is deployed on Render using Docker, with GitHub Actions
for continuous integration.

The application implements request validation, concurrency limits,
request budgets, environment-based credential management, and
non-root container execution.

**Live application:** https://astra-agentic-llm-recommendation-engine.onrender.com/

## Limitations

- Recommendations are based on metadata and LLM-assisted ranking,
  not direct task-specific model benchmarks.
- Published inference pricing does not represent actual billing.
- External provider availability and quotas apply.
- Free hosting is subject to cold starts.
- Telemetry storage and process-local request counters may reset.
- Permissive model licenses do not establish full open-source AI compliance.

## Contributing

Issues and pull requests are welcome. Changes should include
relevant tests and documentation.

## License

See [LICENSE](LICENSE).

## Author

**Harish B** — Generative AI Engineer | FDE | Programmer

[LinkedIn](https://www.linkedin.com/in/harish-joy/) ·
[GitHub](https://github.com/Craziprogrammerharish) ·
[X](https://x.com/Harish1_8_) ·
[Email](mailto:harish1309159@gmail.com)

---

Discover. Recommend. Evaluate. Optimize.
