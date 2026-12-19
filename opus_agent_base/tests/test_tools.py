from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock, patch

import pytest
from mcp.types import TextContent
from opus_agent_base.tools.custom_tools_manager import CustomToolsManager
from opus_agent_base.tools.fastmcp_client_helper import FastMCPClientHelper
from opus_agent_base.tools.higher_order_tools_manager import HigherOrderToolsManager
from opus_agent_base.tools.mcp_manager import MCPManager
from opus_agent_base.tools.mcp_server_registry import MCPServerRegistry
from opus_agent_base.tools.meta_tools_manager import MetaToolsManager
from opus_agent_base.tools.openapi_meta_tool import OpenAPIMetaTool


@pytest.mark.parametrize("enabled", [True, False])
@pytest.mark.asyncio
async def test_registration_flags(enabled):
    config, agent, client = Mock(), Mock(), Mock()
    config.get_setting.side_effect = lambda key, default=False: (
        enabled if key.startswith("mcp_config.") else default
    )
    custom = Mock(config_key="demo")
    higher = Mock(config_key="demo", initialize_tools=AsyncMock())
    CustomToolsManager(config, None, None, agent).initialize_tools([custom])
    config.get_setting.assert_called_with("mcp_config.demo.enabled")
    await HigherOrderToolsManager(config, agent, client).initialize_tools([higher])
    config.get_setting.assert_called_with("mcp_config.demo.higher_order_tools_enabled")
    if enabled:
        custom.initialize_tools.assert_called_once_with(agent)
        higher.initialize_tools.assert_awaited_once_with(agent, client)
    else:
        custom.initialize_tools.assert_not_called()
        higher.initialize_tools.assert_not_awaited()


@pytest.mark.asyncio
async def test_server_selection():
    config = Mock()
    config.get_setting.return_value = False
    manager = MCPManager.__wrapped__(config)
    server = MCPServerRegistry().get_filesystem_mcp_server()
    assert not manager.add_mcp_server(server)
    assert await manager.initialize_fastmcp_client_context() is None
    config.get_setting.side_effect = [False, True]
    manager.add_mcp_servers([server])
    assert manager.enabled_servers == ["desktop_commander"]
    assert manager.config["mcpServers"][server.name]["command"] == "npx"


@pytest.mark.parametrize("parse,expected", [(True, [1]), (False, ["1"])])
def test_mcp_text(parse, expected):
    result = SimpleNamespace(content=[TextContent(type="text", text="1")])
    assert FastMCPClientHelper().parse_result(result, parse) == {"data": expected}


@pytest.mark.asyncio
async def test_meta_failure_isolated():
    manager = MetaToolsManager(Mock(), Mock())
    bad = Mock(initialize_tools=AsyncMock(side_effect=ValueError("invalid spec")))
    good = Mock(initialize_tools=AsyncMock(return_value="registered"))
    await manager.initialize_tools([bad, good])
    assert manager.agent_tools == ["registered"]


@pytest.mark.asyncio
async def test_yaml_spec():
    url = "https://example.invalid/api"
    tool = OpenAPIMetaTool("demo", Mock(), "demo", {"spec_url": url})
    with patch("opus_agent_base.tools.openapi_meta_tool.httpx.AsyncClient") as client:
        get = client.return_value.__aenter__.return_value.get
        get.return_value = Mock(headers={"content-type": "text/yaml"}, text="paths: {}")
        assert await tool.load_spec() == {"paths": {}}
        get.assert_awaited_once_with(url)
        get.return_value.raise_for_status.assert_called_once()
