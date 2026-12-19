import sys
from unittest.mock import Mock

import pytest
from opus_agent_base.common.tracing import configure_tracing


@pytest.fixture
def logfire(monkeypatch):
    configure_tracing.cache_clear()
    module = Mock()
    monkeypatch.setitem(sys.modules, "logfire", module)
    yield module
    configure_tracing.cache_clear()


def test_disabled_by_default(monkeypatch, logfire):
    monkeypatch.delenv("OPUS_LOGFIRE", raising=False)
    configure_tracing()
    assert not logfire.mock_calls


def test_opt_in_once_without_content(monkeypatch, logfire):
    monkeypatch.setenv("OPUS_LOGFIRE", "true")
    configure_tracing()
    configure_tracing()
    logfire.configure.assert_called_once_with(
        service_name="opus-agents", send_to_logfire="if-token-present"
    )
    logfire.instrument_pydantic_ai.assert_called_once_with(include_content=False)
