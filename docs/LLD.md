# Low-level design
- app.py: Query validates task and strict flag; recommend gates concurrency and request budget, discovers router and invokes graph. Secret read from environment only.
- security.py: Budget.admit uses a locked rolling hour/day window; global cap covers all admitted requests.
- engine.py: discovery, prepare, rank, finish nodes; state carries models, usage and telemetry. Fallback uses keyword ordering.
- mcp_server.py: discover_models and verify_models tools over stdio.
- catalog.py: OpenRouter fetch and parallel Hugging Face license checks.
- static/: DOM rendering via textContent; HTTPS links only; JSON export.

## V4 constraints and result contract
`Query` accepts free_only, tools_only, input_tokens, output_tokens, min_context and max_cost. `recommendation.eligible` enforces published prices, context and known output limits before ranking. `estimate` multiplies per-token prices by requested token counts; missing prices yield null. `details` attaches modalities, supported parameters, source links, metadata timestamp and optional upstream architecture/parameter count. `finish` returns only validated candidate IDs. UI uses textContent for untrusted text. No model execution or benchmark is performed.
