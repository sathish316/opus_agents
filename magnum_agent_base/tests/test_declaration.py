import asyncio
from pathlib import Path

import pytest
from jsonschema import ValidationError
from magnum_agent_base.declaration import load_agent
from magnum_agent_base.pydantic_adapter import PydanticAIAdapter
from pydantic_ai.models.test import TestModel

from examples.greeter import install_greet

SAMPLE = Path(__file__).parents[2] / "examples/greeter.yaml"


def test_native_agent():
    async def run():
        model = TestModel(custom_output_text=None)
        agent = await load_agent(
            SAMPLE, PydanticAIAdapter(model), {"custom/greet": install_greet}
        )
        assert agent.name == "greeter"
        result = await agent.run("Welcome someone")
        assert "Hello, " in result.output

    asyncio.run(run())


@pytest.mark.parametrize(
    "extra, error",
    [
        ("version2: 2", ValidationError),
        ("  - plugin: custom/greet", ValueError),
        ("  - plugin: meta/missing", ValueError),
    ],
)
def test_invalid_before_install(tmp_path, extra, error):
    path = tmp_path / "bad.yaml"
    path.write_text(SAMPLE.read_text() + extra)
    with pytest.raises(error):
        asyncio.run(load_agent(path, PydanticAIAdapter(), {"custom/greet": None}))
