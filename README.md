# ai-eval-gate

**Zero-egress CI/CD AI regression gate (GitHub Action + Python CLI).**

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python >= 3.10](https://img.shields.io/badge/python-%3E%3D3.10-blue.svg)](pyproject.toml)

## The Problem

Someone tweaks two sentences in a system prompt, tests it once on their laptop with a friendly input, and merges to `main`. Ten minutes later, your downstream JSON parser is throwing exceptions in production because the model started apologizing in prose—and p95 latency quietly doubled.

`ai-eval-gate` treats prompt and model updates like real software: run a golden JSONL dataset on every Pull Request, enforce JSON schemas, regex policy rules, accuracy thresholds, and p95 latency budgets, and post a Markdown pass/fail report directly on the PR before broken behavior ships.

## Measured Benchmark

Run `python3 benchmarks/bench_gate.py` ([benchmarks/bench_gate.py](benchmarks/bench_gate.py)) locally to reproduce:

| Metric | Measured Result |
| :--- | :--- |
| Golden Cases Evaluated | `500` |
| Total Suite Execution Time | `0.84 ms` |
| p95 Gate Overhead | `0.00 ms` (`< 0.01 ms`) |
| Runtime Dependencies | `0` (Python stdlib only) |

## 60-Second Quickstart

**Requirements:** Python `>= 3.10`. Zero third-party runtime dependencies.

### Try the Instant Demo

```bash
git clone https://github.com/yoursamitgupta/ai-eval-gate.git
cd ai-eval-gate

# Simulates a broken prompt PR failing JSON contract & p95 latency gates
PYTHONPATH=src python3 -m ai_eval_gate.cli demo
```

### Install & Run Against a Golden Dataset

```bash
pip install -e .

ai-eval-gate gate \
  --dataset examples/golden-dataset.jsonl \
  --config examples/eval-gate.yaml \
  --out eval-report.md
```

Exits `0` when all thresholds pass, and `1` (`FAIL (MERGE BLOCKED)`) when accuracy or p95 latency regresses.

### GitHub Actions (`action.yml`)

```yaml
- uses: yoursamitgupta/ai-eval-gate@main
  with:
    dataset: examples/golden-dataset.jsonl
    config: examples/eval-gate.yaml
```

On `pull_request` events, the composite action automatically posts `eval-report.md` as a PR comment.

## How It Works

Each line in `golden-dataset.jsonl` defines a test case (`id`, `actual_output`, `require_json`, `required_keys`, `forbidden_patterns`, `expected_keywords`, optional `expected_answer`, `min_score`, and `simulated_latency_ms`), evaluated against `eval-gate.yaml`:

```yaml
min_accuracy: 0.85
max_p95_ms: 1500
judge_model: llama3.2
# ollama_url: http://127.0.0.1:11434  # optional local LLM-as-a-judge
```

1. **JSON Schema & Contract Validation:** Verifies valid JSON objects and presence of all `required_keys`.
2. **Deterministic Policy Rules:** Fails any output matching case-insensitive `forbidden_patterns` regexes.
3. **Accuracy Scoring:** Uses a fast local keyword judge by default (`expected_keywords`), a custom Python `judge_fn`, or an optional local Ollama endpoint (`ollama_url` + `judge_model`).
4. **p95 Latency & Accuracy Gate:** Blocks merge if `accuracy < min_accuracy` or `p95_latency_ms > max_p95_ms`, emitting a Markdown table with per-case pass/fail diagnostics.

## Documentation & Governance

- [Architecture](ARCHITECTURE.md) — evaluation pipeline flow
- [Security](SECURITY.md) — zero-egress guarantee and disclosure policy
- [Contributing](CONTRIBUTING.md) — development and PR guidelines
- [Code of Conduct](CODE_OF_CONDUCT.md)
- [License](LICENSE) — MIT
