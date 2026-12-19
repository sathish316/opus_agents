# Logfire tracing

Tracing is off by default. Install `opus-agent-base[tracing]` or run
`uv sync --all-packages --extra tracing` in this workspace. Set
`OPUS_LOGFIRE=true` before starting the CLI. Supply `LOGFIRE_TOKEN` through
your secret manager to export spans. Without credentials you can inspect
local console output. Logfire also recognizes locally configured credentials.

AgentRunner configures tracing once per process. For a standalone builder,
call `opus_agent_base.common.tracing.configure_tracing()` before building.
Instrumentation applies to all PydanticAI agents in the process. Message
content and tool arguments are excluded. Treat metadata and exception
messages as sensitive. Restart with OPUS_LOGFIRE unset to disable tracing.
