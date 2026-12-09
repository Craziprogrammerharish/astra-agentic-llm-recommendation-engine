# Agent workflow and sequence
```mermaid
sequenceDiagram
 participant U as Browser
 participant A as FastAPI
 participant G as LangGraph
 participant M as MCP
 participant P as Providers
 U->>A: POST task and strict flag
 A->>A: Admission check
 A->>G: Invoke graph
 G->>M: discover_models
 M->>P: Catalog request
 G->>M: verify_models
 M->>P: License metadata
 G->>P: Rank eligible shortlist if configured
 alt Ranking fails or key absent
 G->>G: Keyword fallback
 end
 G-->>A: Results and metrics
 A-->>U: JSON
```
