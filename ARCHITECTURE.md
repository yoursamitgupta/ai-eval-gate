# Architecture — `ai-eval-gate`

```mermaid
flowchart LR
    A[PR Trigger] --> B[ai-eval-gate CLI / action.yml]
    B --> C[golden-dataset.jsonl + eval-gate.yaml]
    C --> D[Schema & Regex Policy Gate]
    D --> E[p95 Latency & Optional Judge Gate]
    E --> F[Markdown PR Regression Report]
```
