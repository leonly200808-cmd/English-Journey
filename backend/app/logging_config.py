"""Safe, rotating local application logs.

Logs intentionally contain request metadata only: never request bodies, credentials,
authorization headers, cookies, or query-string values.
"""
from __future__ import annotations

import logging
import os
from pathlib import Path
import sys
from logging.handlers import RotatingFileHandler


LOGGER_NAME = "english_journey"
MAX_LOG_BYTES = 2 * 1024 * 1024
BACKUP_COUNT = 3


def configure_logging(log_file: str | Path | None = None, *, console: bool = True) -> logging.Logger:
    logger = logging.getLogger(LOGGER_NAME)
    logger.setLevel(logging.INFO)
    logger.propagate = False

    for handler in list(logger.handlers):
        logger.removeHandler(handler)
        handler.close()

    formatter = logging.Formatter(
        fmt="%(asctime)s %(levelname)s %(message)s",
        datefmt="%Y-%m-%dT%H:%M:%S",
    )

    if console:
        stream_handler = logging.StreamHandler(sys.stdout)
        stream_handler.setFormatter(formatter)
        logger.addHandler(stream_handler)

    if log_file is None:
        configured_path = os.getenv("EJ_LOG_FILE")
        path = Path(configured_path).expanduser() if configured_path else (
            Path(__file__).resolve().parents[1] / "logs" / "english_journey.log"
        )
    else:
        path = Path(log_file).expanduser()

    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        file_handler = RotatingFileHandler(
            path,
            maxBytes=MAX_LOG_BYTES,
            backupCount=BACKUP_COUNT,
            encoding="utf-8",
        )
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    except OSError as exc:
        logger.warning("file_logging_unavailable error_type=%s", type(exc).__name__)

    return logger
