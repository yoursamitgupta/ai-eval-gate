"""Core golden-dataset AI regression gate engine."""

from __future__ import annotations

import json
import re
import time
import urllib.request
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional


def load_jsonl_dataset(path: str | Path) -> List[Dict[str, Any]]:
    cases: List[Dict[str, Any]] = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            stripped = line.strip()
            if stripped:
                cases.append(json.loads(stripped))
    return cases


def load_config(path: Optional[str | Path]) -> Dict[str, Any]:
    defaults: Dict[str, Any] = {
        "min_accuracy": 0.85,
        "max_p95_ms": 1500.0,
        "ollama_url": None,
        "judge_model": "llama3.2",
    }
    if not path or not Path(path).exists():
        return defaults
    raw = Path(path).read_text(encoding="utf-8")
    for line in raw.splitlines():
        clean = line.strip()
        if not clean or clean.startswith("#") or ":" not in clean:
            continue
        k, v = [p.strip() for p in clean.split(":", 1)]
        v = v.strip("\"'")
        if k in ("min_accuracy", "max_p95_ms"):
            defaults[k] = float(v)
        elif k in ("ollama_url", "judge_model"):
            defaults[k] = None if v.lower() in ("null", "none", "") else v
    return defaults


def _default_keyword_judge(output: str, expected_keywords: List[str]) -> float:
    if not expected_keywords:
        return 1.0
    lower = output.lower()
    hits = sum(1 for kw in expected_keywords if str(kw).lower() in lower)
    return hits / len(expected_keywords)


def _ollama_judge(output: str, expected: str, ollama_url: str, model: str) -> float:
    prompt = f"Score 0.0 to 1.0 accuracy only as a float.\nExpected: {expected}\nActual: {output}"
    req = urllib.request.Request(
        f"{ollama_url.rstrip('/')}/api/generate",
        data=json.dumps({"model": model, "prompt": prompt, "stream": False}).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=10) as resp:
        data = json.loads(resp.read().decode("utf-8"))
        m = re.search(r"0(?:\.\d+)?|1(?:\.0+)?", str(data.get("response", "0")))
        return float(m.group(0)) if m else 0.0


def evaluate_dataset(
    cases: List[Dict[str, Any]],
    config: Optional[Dict[str, Any]] = None,
    judge_fn: Optional[Callable[[str, List[str]], float]] = None,
) -> Dict[str, Any]:
    cfg = config or load_config(None)
    min_accuracy = float(cfg.get("min_accuracy", 0.85))
    max_p95_ms = float(cfg.get("max_p95_ms", 1500.0))
    ollama_url = cfg.get("ollama_url")
    judge_model = str(cfg.get("judge_model", "llama3.2"))

    results: List[Dict[str, Any]] = []
    latencies: List[float] = []

    for item in cases:
        t0 = time.perf_counter()
        output = str(item.get("actual_output", ""))
        errors: List[str] = []
        schema_valid = True

        if item.get("require_json", False):
            try:
                parsed = json.loads(output)
                if not isinstance(parsed, dict):
                    schema_valid = False
                    errors.append("Expected JSON object")
                else:
                    for key in item.get("required_keys", []):
                        if key not in parsed:
                            schema_valid = False
                            errors.append(f"Missing key: {key}")
            except json.JSONDecodeError:
                schema_valid = False
                errors.append("Invalid JSON")

        for pat in item.get("forbidden_patterns", []):
            if re.search(pat, output, re.IGNORECASE):
                schema_valid = False
                errors.append(f"Forbidden pattern: {pat}")

        expected_kw = item.get("expected_keywords", [])
        if judge_fn is not None:
            score = judge_fn(output, expected_kw)
        elif ollama_url and item.get("expected_answer"):
            score = _ollama_judge(output, str(item["expected_answer"]), str(ollama_url), judge_model)
        else:
            score = _default_keyword_judge(output, expected_kw)

        lat_ms = float(item["simulated_latency_ms"]) if "simulated_latency_ms" in item else (time.perf_counter() - t0) * 1000.0
        latencies.append(lat_ms)

        passed = schema_valid and score >= float(item.get("min_score", 0.7))
        results.append(
            {
                "id": item.get("id", "unnamed"),
                "passed": passed,
                "schema_valid": schema_valid,
                "score": round(score, 3),
                "latency_ms": round(lat_ms, 2),
                "errors": errors,
            }
        )

    latencies.sort()
    p95 = latencies[int(len(latencies) * 0.95)] if latencies else 0.0
    passed_count = sum(1 for r in results if r["passed"])
    accuracy = passed_count / len(results) if results else 1.0
    schema_rate = sum(1 for r in results if r["schema_valid"]) / len(results) if results else 1.0
    gate_passed = accuracy >= min_accuracy and p95 <= max_p95_ms

    return {
        "gate_passed": gate_passed,
        "accuracy": round(accuracy, 4),
        "schema_pass_rate": round(schema_rate, 4),
        "p95_latency_ms": round(p95, 2),
        "min_accuracy": min_accuracy,
        "max_p95_ms": max_p95_ms,
        "total_cases": len(results),
        "passed_cases": passed_count,
        "results": results,
    }


def format_markdown_report(report: Dict[str, Any]) -> str:
    badge = "PASS" if report["gate_passed"] else "FAIL (MERGE BLOCKED)"
    lines = [
        f"## AI Eval Regression Gate — **{badge}**",
        "",
        f"- **Accuracy:** {report['accuracy'] * 100:.1f}% (threshold: {report['min_accuracy'] * 100:.1f}%)",
        f"- **Schema Pass Rate:** {report['schema_pass_rate'] * 100:.1f}%",
        f"- **p95 Latency:** {report['p95_latency_ms']:.2f} ms (limit: {report['max_p95_ms']:.0f} ms)",
        "",
        "| Case ID | Status | Schema | Score | Latency | Notes |",
        "| :--- | :--- | :--- | :--- | :--- | :--- |",
    ]
    for r in report["results"]:
        notes = "; ".join(r["errors"]) if r["errors"] else "—"
        lines.append(
            f"| `{r['id']}` | {'PASS' if r['passed'] else 'FAIL'} | {'OK' if r['schema_valid'] else 'INVALID'} | {r['score'] * 100:.0f}% | {r['latency_ms']} ms | {notes} |"
        )
    return "\n".join(lines)
