"""Framework-independent Magnum Agents declaration loader."""

import json
from abc import ABC, abstractmethod
from collections.abc import Mapping
from pathlib import Path
from typing import Any, TypedDict

from jsonschema import Draft7Validator
from ruamel.yaml import YAML

_SCHEMA = Draft7Validator(
    json.loads(Path(__file__).with_name("agent.schema.json").read_text())
)


class ToolSpec(TypedDict):
    plugin: str
    options: dict[str, Any]


class AgentSpec(TypedDict):
    version: int
    name: str
    instructions: str
    model: str
    tools: list[ToolSpec]


class MagnumAgentAdapter[Agent, Plugin](ABC):
    @abstractmethod
    async def build(self, spec: AgentSpec, plugins: Mapping[str, Plugin]) -> Agent:
        """Construct a native agent from a validated declaration."""


async def load_agent[Agent, Plugin](
    path: str | Path,
    adapter: MagnumAgentAdapter[Agent, Plugin],
    plugins: Mapping[str, Plugin],
) -> Agent:
    spec = YAML(typ="safe", pure=True).load(Path(path))
    _SCHEMA.validate(spec)
    seen = set()
    for tool in spec.setdefault("tools", []):
        key = tool["plugin"]
        if key in seen:
            raise ValueError(f"Duplicate plugin: {key}")
        if key not in plugins:
            raise ValueError(f"Unknown plugin: {key}")
        seen.add(key)
        tool.setdefault("options", {})
    return await adapter.build(spec, plugins)
