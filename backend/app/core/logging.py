from __future__ import annotations

import logging
import structlog


def configure_logging(debug: bool) -> None:
    """Configure structured logging.

    We keep logging simple and production-friendly:
    - JSON-ish key/value logs via structlog
    - No secret leakage: never log request bodies for auth/LLM routes
    """
    logging.basicConfig(level=logging.DEBUG if debug else logging.INFO, format="%(message)s")

    structlog.configure(
        processors=[
            structlog.processors.add_log_level,
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.StackInfoRenderer(),
            structlog.processors.format_exc_info,
            structlog.processors.JSONRenderer(),
        ],
        wrapper_class=structlog.make_filtering_bound_logger(logging.DEBUG if debug else logging.INFO),
        cache_logger_on_first_use=True,
    )
