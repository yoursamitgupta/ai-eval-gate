"""ai-eval-gate package."""

from .gate import evaluate_dataset, format_markdown_report, load_config, load_jsonl_dataset

__all__ = ["evaluate_dataset", "format_markdown_report", "load_config", "load_jsonl_dataset"]
__version__ = "0.1.0"
