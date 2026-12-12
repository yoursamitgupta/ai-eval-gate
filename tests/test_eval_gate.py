import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from ai_eval_gate import evaluate_dataset, format_markdown_report, load_jsonl_dataset  # noqa: E402


class TestEvalGate(unittest.TestCase):
    def test_golden_dataset_passes(self) -> None:
        ds_path = Path(__file__).resolve().parents[1] / "examples" / "golden-dataset.jsonl"
        cases = load_jsonl_dataset(ds_path)
        report = evaluate_dataset(cases, {"min_accuracy": 0.9, "max_p95_ms": 500})
        self.assertTrue(report["gate_passed"])
        self.assertEqual(report["schema_pass_rate"], 1.0)
        self.assertIn("PASS", format_markdown_report(report))

    def test_broken_prompt_blocks_merge(self) -> None:
        report = evaluate_dataset(
            [
                {
                    "id": "bad-json",
                    "require_json": True,
                    "required_keys": ["intent"],
                    "expected_keywords": ["refund"],
                    "actual_output": "not json",
                    "simulated_latency_ms": 2000,
                }
            ],
            {"min_accuracy": 0.85, "max_p95_ms": 1500},
        )
        self.assertFalse(report["gate_passed"])
        self.assertIn("FAIL (MERGE BLOCKED)", format_markdown_report(report))


if __name__ == "__main__":
    unittest.main()
