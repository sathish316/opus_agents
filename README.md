# Magnum Agents

Declare an agent once in YAML, then run it with Python and PydanticAI or TypeScript and Mastra. Both runtimes validate the same [v1 schema](magnum_agent_base/src/magnum_agent_base/agent.schema.json) and return a native agent. Choose a runtime in application code so the declaration stays portable.

## Try the shared agent

[examples/greeter.yaml](examples/greeter.yaml) supplies the model, instructions and tool settings.

```yaml
version: 1
name: greeter
instructions: Use greet to welcome the person by name.
model: openai/gpt-4o-mini
tools:
  - plugin: custom/greet
    options:
      prefix: Hello
```

Run either example from the repository root with OPENAI_API_KEY set in the environment. The demos make a model request. The tests run offline after installation.

| Runtime | Install | Test | Run |
| --- | --- | --- | --- |
| Python 3.12+ | `uv sync --extra dev` | `uv run --extra dev python -m pytest` | `uv run python examples/greeter.py "Welcome Ada"` |
| Node.js 24 | `npm --prefix typescript ci` | `npm --prefix typescript test` | `npm --prefix typescript run demo -- "Welcome Ada"` |

## Extend the framework

Use a provider/model identifier supported by both frameworks. PydanticAI converts the first slash to its provider separator. Use YAML 1.2 with JSON-compatible option values. Quote identifiers and dates that should remain strings. Omit tools for a text-only agent.

Register trusted plugin code under a unique kind/name key. The loader rejects missing registrations and repeated keys before running any installer. Plugins run in declaration order and must validate their own options. Keep credentials and client lifetimes in application code. Only load declarations you trust to select the model and the registered capabilities.

* **Python** — [greeter.py](examples/greeter.py) maps a key to an async installer receiving the native agent and options. To reuse a CustomTool, call `tool.initialize_tools(agent)` inside the installer. For a HigherOrderTool await `tool.initialize_tools(agent, client_context)` with a live MCP context. For a MetaTool await its setup and initialization methods.
* **TypeScript** — [demo.ts](typescript/demo.ts) registers a [factory](typescript/greet.ts) returning a map of Mastra tools. An async factory can discover multiple tools from a service. Tool names must be unique across factories.
* **Another framework** — implement MagnumAgentAdapter in [Python](magnum_agent_base/src/magnum_agent_base/declaration.py) or [TypeScript](typescript/declaration.ts) and pass it to load_agent or loadAgent. A new language can reuse the schema and example as fixtures.

Plugin implementations are runtime-specific. The bundled productivity integrations and interactive CLI currently run in Python. To migrate, reinstall the renamed packages, update imports to `magnum_agent_base` and `magnum_todo_agent`, and copy your settings to `~/.magnumai/magnum-config.yml`. See the [CLI guide](docs/USER_GUIDE.md) for setup.

## Python builder and bundled agents

Example of an Agent built with MagnumAgents framework:
```python
    # Build DeepWork Scheduling Agent
    config_manager = ConfigManager()
    deepwork_agent = (
        DeepWorkAgentBuilder(config_manager)
        .name("deepwork-agent")
        .set_system_prompt_keys(["magnum_agent_instruction", "deepwork_agent_instruction"])
        .add_instructions_manager()
        .add_model_manager()
        .custom_tool(TodoistTools())
        .higher_order_tool(ClockwiseHigherOrderTool())
        .meta_tool(HackerNewsMetaTool(config_manager))
        .build()
    )

    # Run DeepWork Scheduling Agent
    agent_runner = AgentRunner(deepwork_agent)
    await agent_runner.run_agent()
```

MagnumAgents has bundled AI Agents and Tools for specific domains. MagnumTodoAgent is a bundled Agent that focuses on Productivity & Collaboration software using Google Calendar, Slack, Zoom, Todo lists, Notes etc

The goal of MagnumTodoAgent is to make the software we use everyday for Productivity, Collaboration, Software development etc more seamless and predictable/reliable - almost like having your own Jarvis. To see how MagnumTodoAgent is more seamless than using Cursor or ClaudeDesktop with MCP servers for certain use cases, refer to [docs/COMPARE_CURSOR_MCP_VS_MAGNUM.md](docs/COMPARE_CURSOR_MCP_VS_MAGNUM.md).

Both the framework and bundled Agents are extensible/hackable, making it easy to extend them to suit your unique workflows and frequently used software.

## MagnumAgents Framework - Getting started

MagnumAgents framework can be used to build your own Tools or build your own Agent. Refer to the following guides to get started:
* **[Build a Custom tool](docs/GUIDE_ADD_CUSTOM_TOOL.md)** - Custom tools extend the capability of Agent, similar to function tools
* **[Build a Higher Order tool](docs/GUIDE_ADD_HIGHER_ORDER_TOOL.md)** - Higher order tools are capabilities on top of one or more existing MCP servers/tools, to make them easier to use for the Agent.
* **[Build a Meta tool](docs/GUIDE_ADD_META_TOOL.md)** - Meta tools are re-usable tools on top of existing patterns like OpenAPI specs, which can be built with minimal code.
* **[Build an agent](docs/GUIDE_BUILD_AN_AGENT.md)** - A Complete Agent demonstrating how to use all aspects of the framework

The framework is built on top of [PydanticAI](https://ai.pydantic.dev/) and [FastMCP](https://gofastmcp.com/)

## MagnumTodoAgent - Getting started

Read Setup and User guide in [Installation and User Guide](docs/USER_GUIDE.md) to use MagnumAgents with Productivity/Collaboration software like Google Calendar, Slack, Todoist, Obsidian, Zoom etc.

Read [Contributing Guide](CONTRIBUTING_GUIDE.md) for development and contributing features to the framework or bundled tools.

## MagnumAgents Framework - Features

* Manage AI Agents orchestration, Models, MCP servers, Custom tools, Higher order tools, Prompts
* CLI for Agents, CLI for Slash commands
* Config management
* Prompt management
* Model management using Frontier models and Local LLMs like gpt-oss, Qwen3, Ollama3
* MCP server integrations
* Custom tools and Higher order tools that enhance MCP servers
* Coming soon - Plugins, Integration with existing AI tools like Cursor/ClaudeDesktop, Local models end-to-end

## MagnumTodoAgent - Features

Key features for Productivity & Collaboration tools are:
* Productivity
   * Todo lists - Daily & weekly reviews, Your custom GTD or task prioritization framework
   * Notetaking - Index and Ask questions to your notes
* Collaboration
   * Google Calendar or Clockwise - Get meeting briefings, schedule deep work, optimize your calendar
   * Slack - Catch up on team/project specific channels
   * Zoom or Loom - Ask follow-up questions to meeting transcripts
   * Gmail (Coming soon) - Apply your own personal workflows to achieve Inbox Zero
* Security
   * Built-in data security ensures you can only authenticate and authorize tools through workplace-approved methods and OAuth
   * Sensitive data can be configured to run exclusively on Local LLMs such as gpt-oss, Qwen3, Ollama3.

## Installation and User Guide

[Installation and User Guide](docs/USER_GUIDE.md)

## Development and Contributing Guide

[Contributing Guide](CONTRIBUTING_GUIDE.md)

If your favourite software or custom workflow is not present here, please see the [Contributing Guide](CONTRIBUTING_GUIDE.md) and raise a Pull request

## License

[MIT](LICENSE)
