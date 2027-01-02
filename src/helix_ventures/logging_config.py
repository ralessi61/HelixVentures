"""Structured JSON logging with trace_id propagation and secret redaction."""

import logging
import re
import sys
from typing import Any

import structlog

_SENSITIVE_KEYS = ("key", "token", "secret", "password", "authorization", "cookie")
_SECRET_PATTERNS = re.compile(
    r"(sk-[A-Za-z0-9_\-]{10,}|tvly-[A-Za-z0-9_\-]{10,}|lsv2_[A-Za-z0-9_\-]{10,}|"
    r"Bearer\s+[A-Za-z0-9\-._~+/]+=*|"
    r'(?:api_key|token|password|secret)\s*[=:]\s*["\']?[^"\'\s,}]+)',
    re.IGNORECASE,
)


def _scrub(value: Any) -> Any:
    """Recursively redact sensitive keys and secret patterns."""
    if isinstance(value, dict):
        return {
            k: "***REDACTED***"
            if any(s in str(k).lower() for s in _SENSITIVE_KEYS)
            else _scrub(v)
            for k, v in value.items()
        }
    if isinstance(value, list):
        return [_scrub(item) for item in value]
    if isinstance(value, str):
        return _SECRET_PATTERNS.sub("***REDACTED***", value)
    return value


def mask_sensitive_data(_, __, event_dict: dict) -> dict:
    """Structlog processor that redacts credentials and secret tokens."""
    return _scrub(event_dict)


_CONFIGURED = False


def configure_logging() -> None:
    """Configure structured JSON logging with trace_id and secret masking."""
    global _CONFIGURED
    if _CONFIGURED:
        return

    # Prevent HTTP stdlib libraries from printing Authorization headers in DEBUG
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("httpcore").setLevel(logging.WARNING)

    structlog.configure(
        processors=[
            structlog.contextvars.merge_contextvars,
            structlog.processors.add_log_level,
            structlog.processors.TimeStamper(fmt="iso"),
            mask_sensitive_data,
            structlog.processors.JSONRenderer(),
        ],
        logger_factory=structlog.PrintLoggerFactory(file=sys.stderr),
        # Structlog’s JSON logs goto stderr (the standard for CLIs, Docker, and FastAPI), keeping stdout clear for MCP.
    )
    _CONFIGURED = True


def get_logger(name: str) -> Any:
    """Configure structured logging once and return a named child logger."""
    configure_logging()
    return structlog.get_logger().bind(logger=f"helix_ventures.{name}")
