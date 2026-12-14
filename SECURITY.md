# Security Policy & Zero-Egress Guarantee

## Zero-Egress Guarantee
`ai-eval-gate` runs **100% locally or inside your GitHub Actions runner**:
- **Deterministic-first gating:** JSON schema, regex policy, and p95 latency checks execute locally with zero outbound network calls.
- **Opt-in LLM-as-a-judge:** External/local Ollama judge calls occur only when explicitly configured in `eval-gate.yaml`.

## Reporting a Vulnerability
Report security issues privately to **32707843+yoursamitgupta@users.noreply.github.com** (48-hour acknowledgment SLA).
