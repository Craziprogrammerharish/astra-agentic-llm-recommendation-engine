# ASTRA AI — HLD
## Requirements
Discover live models, enforce user constraints, rank up to five, expose source-backed metadata and estimated token charges, measure execution and collect feedback. Never invent benchmark scores or bypass hard filters.
```mermaid
graph TD
 U[Browser] --> A[FastAPI gateway]
 A --> B[Request budget and concurrency gate]
 B --> G[LangGraph workflow]
 G --> M[MCP stdio subprocess]
 M --> O[OpenRouter catalog]
 M --> H[Hugging Face metadata]
 G --> R[Groq inference]
 G --> E[Evaluation and bounded repair]
 G --> S[SQLite metrics and feedback]
 G -. optional traces .-> L[Langfuse]
 S --> U
 G --> U
 D[Labelled offline dataset] --> V[Ranking evaluation]
 V -. optional .-> ML[MLflow]
```
## Design decisions
One container and worker, no graph database, no vector store, no separate metrics service. MCP subprocess per tool call. Groq is optional at runtime; deterministic ranking fallback. Hard constraints run before verification and ranking. License allowlist is not legal advice or full open-source certification. Context and known output limits are checked; unknown output limits are disclosed. Token cost excludes other provider fees. Model publisher namespace is not verified developer identity. Model cards and catalog links are source pointers, not guaranteed deployment availability.
## Reliability and scale
Bounded repair of invalid recommendations; external discovery failures return 502. In-memory quotas reset on restart; shared proxy IPs can share limits. Use a shared limiter and external database before scaling replicas. SQLite stores aggregate run records, not task text. Persistent cloud storage depends on host. Langfuse optional; offline MLflow separate from serving. No actual model-weight fine-tuning or automatic learning.
