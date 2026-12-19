import asyncio
import sys
from pathlib import Path

from magnum_agent_base.declaration import load_agent
from magnum_agent_base.pydantic_adapter import PydanticAIAdapter


async def install_greet(agent, options):
    prefix = options["prefix"]
    if not isinstance(prefix, str):
        raise ValueError("prefix must be a string")

    @agent.tool_plain
    async def greet(name: str) -> str:
        """Welcome someone by name."""
        return f"{prefix}, {name}!"


async def main():
    agent = await load_agent(
        Path(__file__).with_suffix(".yaml"),
        PydanticAIAdapter(),
        {"custom/greet": install_greet},
    )
    print((await agent.run(sys.argv[1])).output)


if __name__ == "__main__":
    asyncio.run(main())
