"""Install native PydanticAI tools, including existing manager-backed tools."""

from collections.abc import Awaitable, Callable, Mapping
from typing import Any

from pydantic_ai import Agent
from pydantic_ai.models import Model

from .declaration import AgentSpec, MagnumAgentAdapter

Installer = Callable[[Agent, dict[str, Any]], Awaitable[None]]


class PydanticAIAdapter(MagnumAgentAdapter[Agent, Installer]):
    def __init__(self, model: Model | None = None):
        self.model = model

    async def build(self, spec: AgentSpec, plugins: Mapping[str, Installer]) -> Agent:
        agent = Agent(
            self.model or spec["model"].replace("/", ":", 1),
            name=spec["name"],
            instructions=spec["instructions"],
        )
        for tool in spec["tools"]:
            await plugins[tool["plugin"]](agent, tool["options"])
        return agent
