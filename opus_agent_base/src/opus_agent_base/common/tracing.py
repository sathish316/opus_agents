"""Opt-in process-wide PydanticAI tracing."""

import os
from functools import cache


@cache
def configure_tracing() -> None:
    """Call once at startup, before constructing agents."""
    if os.getenv("OPUS_LOGFIRE", "").lower() not in {"true", "1"}:
        return

    try:
        import logfire
    except ImportError as exc:
        raise RuntimeError(
            "Install opus-agent-base[tracing] to enable Logfire"
        ) from exc

    logfire.configure(service_name="opus-agents", send_to_logfire="if-token-present")
    logfire.instrument_pydantic_ai(include_content=False)
