import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from ai_eval_gate import evaluate_dataset  # noqa: E402


def main() -> None:
    cases = [
        {
            "id": f"case-{i}",
            "require_json": True,
            "required_keys": ["intent", "confidence"],
            "expected_keywords": ["support"],
            "actual_output": '{"intent":"support","confidence":0.95}',
        }
        for i in range(500)
    ]
    t0 = time.perf_counter()
    report = evaluate_dataset(cases, {"min_accuracy": 0.95, "max_p95_ms": 50})
    total_ms = (time.perf_counter() - t0) * 1000.0
    print("| Metric | Measured Value |")
    print("| :--- | :--- |")
    print(f"| Golden Cases Evaluated | {report['total_cases']} |")
    print(f"| Total Suite Time | {total_ms:.2f} ms |")
    print(f"| p95 Gate Overhead | {report['p95_latency_ms']:.2f} ms |")


if __name__ == "__main__":
    main()
