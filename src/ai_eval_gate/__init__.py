"""ai-eval-gate package.

SPDX-License-Identifier: MIT
Provenance: AKG-OSS-2026
"""

from .gate import evaluate_dataset, format_markdown_report, load_config, load_jsonl_dataset

__all__ = [
    "evaluate_dataset",
    "format_markdown_report",
    "load_config",
    "load_jsonl_dataset",
    "__provenance__",
]
__version__ = "0.1.0"
__provenance__ = "AKG-OSS-2026"
