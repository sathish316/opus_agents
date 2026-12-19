from unittest.mock import AsyncMock, Mock, patch

import pytest
from opus_agent_base.agent.agent_builder import AgentBuilder
from opus_agent_base.agent.agent_manager import AgentManager
from opus_agent_base.agent.agent_runner import AgentRunner
from opus_agent_base.model.model_manager import ModelManager
from opus_agent_base.prompt.instructions_manager import InstructionsManager


def test_missing_instructions(tmp_path):
    prompts = InstructionsManager()
    with pytest.raises(KeyError):
        prompts.get("missing")
    with pytest.raises(FileNotFoundError):
        prompts.put_from_file("missing", tmp_path / "missing")


def test_build_with_prompts_and_types(tmp_path):
    path = tmp_path / "prompt.md"
    path.write_text("second")
    builder = AgentBuilder(Mock()).add_instructions_manager()
    builder.config_manager.get_setting.return_value = False
    builder.instructions_manager.put("a", "first")
    builder.instruction("b", path).set_system_prompt_keys(["a", "b"])
    builder.model_manager = Mock()
    builder.set_deps_type(dict).set_output_type(int)
    with patch("opus_agent_base.agent.agent_builder.Agent") as agent:
        assert builder.build_agent() is agent.return_value
        agent.assert_called_once_with(
            system_prompt="first\nsecond",
            tools=[],
            model=builder.model_manager.get_model(),
            deps_type=dict,
            output_type=int,
        )


def test_enabled_models():
    config = Mock()
    config.get_setting.return_value = [
        {"provider": "openai", "enabled": True, "model": "chosen"},
        {"provider": "anthropic", "enabled": False, "model": "ignored"},
    ]
    module = "opus_agent_base.model.model_manager"
    with patch(module + ".OpenAIProvider"), patch(module + ".OpenAIChatModel") as model:
        manager = ModelManager(config)
        assert manager.get_enabled_models() == ["chosen"]
        assert manager.get_model() is model.return_value
        assert model.call_args.args == ("chosen",)


@pytest.mark.asyncio
async def test_manager_without_servers():
    builder = AgentBuilder(Mock()).add_instructions_manager()
    builder.config_manager.get_setting.return_value = False
    builder.set_system_prompt_keys([])
    builder.model_manager = Mock()
    manager = AgentManager.__wrapped__("demo", builder)
    module = "opus_agent_base.agent.agent_manager"
    with patch(module + ".Agent") as agent, patch(module + ".MCPManager") as mcp:
        client = mcp.return_value
        client.initialize_fastmcp_client_context = AsyncMock(return_value=None)
        client.inspect_fastmcp_client_tools = AsyncMock()
        await manager.initialize_agent()
        assert manager.get_agent() is agent.return_value
        assert agent.call_args.kwargs["tools"] == []


@pytest.mark.asyncio
async def test_runner_reuses_agent():
    module = "opus_agent_base.agent.agent_runner"
    with patch(module + ".quick_setup"), patch(module + ".AgentManager") as manager:
        manager.return_value.initialize_agent = AsyncMock()
        agent = manager.return_value.get_agent.return_value
        agent.to_cli = AsyncMock()
        runner = AgentRunner(Mock())
        await runner.run_agent()
        await runner.run_agent()
        manager.return_value.initialize_agent.assert_awaited_once()
        assert agent.to_cli.await_count == 2
