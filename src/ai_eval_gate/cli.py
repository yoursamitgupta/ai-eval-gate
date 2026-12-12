"""CLI for ai-eval-gate."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .gate import evaluate_dataset, format_markdown_report, load_config, load_jsonl_dataset


DEMO_CASES = [
    {
        "id": "refund-json-contract",
        "require_json": True,
        "required_keys": ["intent", "priority", "action"],
        "expected_keywords": ["refund", "billing"],
        "actual_output": '{"intent":"refund","priority":"high","action":"route_billing"}',
        "simulated_latency_ms": 210,
    },
    {
        "id": "broken-pr-prompt",
        "require_json": True,
        "required_keys": ["intent", "priority", "action"],
        "expected_keywords": ["outage", "escalate"],
        "actual_output": "Sorry, I cannot output JSON for that request.",
        "simulated_latency_ms": 1780,
    },
]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="ai-eval-gate", description="CI/CD AI Regression Gate")
    sub = parser.add_subparsers(dest="command")

    sub.add_parser("demo", help="Simulate a broken prompt PR failing accuracy & latency gates")

    gate_p = sub.add_parser("gate", help="Evaluate a golden-dataset.jsonl file")
    gate_p.add_argument("--dataset", required=True)
    gate_p.add_argument("--config", default=None)
    gate_p.add_argument("--out", default=None)

    args = parser.parse_args(argv)

    if args.command == "demo":
        print("\n=== ai-eval-gate 60-Second Demo ===\n")
        report = evaluate_dataset(DEMO_CASES, {"min_accuracy": 0.9, "max_p95_ms": 1500})
        print(format_markdown_report(report))
        return 0

    if args.command == "gate":
        cases = load_jsonl_dataset(args.dataset)
        cfg = load_config(args.config)
        report = evaluate_dataset(cases, cfg)
        md = format_markdown_report(report)
        print(md)
        if args.out:
            Path(args.out).write_text(md, encoding="utf-8")
        return 0 if report["gate_passed"] else 1

    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
