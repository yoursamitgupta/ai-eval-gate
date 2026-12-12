# ai-eval-gate

**CI/CD AI Regression Gate (GitHub Action + Python CLI)** · **MIT License** · **Zero-Egress**

`ai-eval-gate` runs golden-dataset regression checks (JSON schema validity, deterministic policy rules, p95 latency, and optional Ollama/LLM-judge accuracy) on Pull Requests and posts a Markdown pass/fail report comment.

## 60-Second Quickstart

```bash
PYTHONPATH=src python3 -m ai_eval_gate.cli demo
```

### GitHub Actions (`action.yml`)
```yaml
- uses: yoursamitgupta/ai-eval-gate@main
  with:
    dataset: examples/golden-dataset.jsonl
    config: examples/eval-gate.yaml
```
