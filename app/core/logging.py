from __future__ import annotations

import logging
import logging.config
from typing import Any, Mapping


def configure_logging(level: str = "INFO") -> None:
    """
    Small, predictable logging setup (works well inside Docker).
    Uvicorn adds its own loggers; we keep consistent formatting.
    """
    cfg: Mapping[str, Any] = {
        "version": 1,
        "disable_existing_loggers": False,
        "formatters": {
            "default": {
                "format": "%(asctime)s | %(levelname)s | %(name)s | %(message)s",
            }
        },
        "handlers": {
            "console": {
                "class": "logging.StreamHandler",
                "formatter": "default",
            }
        },
        "root": {"handlers": ["console"], "level": level},
        "loggers": {
            "uvicorn": {"level": level},
            "uvicorn.error": {"level": level},
            "uvicorn.access": {"level": level},
        },
    }
    logging.config.dictConfig(cfg)


def get_logger(name: str) -> logging.Logger:
    return logging.getLogger(name)
