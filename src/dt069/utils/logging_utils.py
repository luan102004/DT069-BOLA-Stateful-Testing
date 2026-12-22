"""
DT069 — Logging Utilities
Cấu hình logging có cấu trúc cho toàn bộ project.
"""

from __future__ import annotations

import json
import logging
import logging.handlers
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Optional


def setup_logging(
    level: int = logging.INFO,
    log_dir: Optional[Path] = None,
    run_id: str = "",
    verbose: bool = False,
) -> logging.Logger:
    """
    Cấu hình logging với:
    - Console output (colored nếu có)
    - File output (log/ directory)
    - Structured JSON format cho file logs
    
    Args:
        level: Logging level (INFO mặc định)
        log_dir: Thư mục lưu log files
        run_id: Run identifier để group logs
        verbose: Nếu True, set level DEBUG
    
    Returns:
        Root logger đã được cấu hình
    """
    if verbose:
        level = logging.DEBUG

    root_logger = logging.getLogger()
    root_logger.setLevel(level)

    # Remove existing handlers
    root_logger.handlers.clear()

    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(level)
    console_fmt = logging.Formatter(
        "%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%H:%M:%S",
    )
    console_handler.setFormatter(console_fmt)
    root_logger.addHandler(console_handler)

    # File handler
    if log_dir:
        log_dir.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        prefix = f"{run_id}_" if run_id else ""
        log_file = log_dir / f"{prefix}{timestamp}.log"

        file_handler = logging.FileHandler(log_file, encoding="utf-8")
        file_handler.setLevel(logging.DEBUG)  # Always capture DEBUG in file
        file_fmt = logging.Formatter(
            "%(asctime)s [%(levelname)s] %(name)s (%(filename)s:%(lineno)d): %(message)s",
        )
        file_handler.setFormatter(file_fmt)
        root_logger.addHandler(file_handler)

        logging.getLogger("dt069").info("Logging to %s", log_file)

    return root_logger


class JsonResultLogger:
    """Logger để lưu experiment results dưới dạng JSON Lines (.jsonl)."""

    def __init__(self, output_file: Path) -> None:
        self.output_file = output_file
        output_file.parent.mkdir(parents=True, exist_ok=True)
        self._file = open(output_file, "a", encoding="utf-8")

    def log(self, record: Dict[str, Any]) -> None:
        """Ghi một record vào file."""
        record["_timestamp"] = datetime.now(timezone.utc).isoformat()
        self._file.write(json.dumps(record, ensure_ascii=False) + "\n")
        self._file.flush()

    def close(self) -> None:
        self._file.close()

    def __enter__(self) -> "JsonResultLogger":
        return self

    def __exit__(self, *args: Any) -> None:
        self.close()
