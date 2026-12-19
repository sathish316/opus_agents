from magnum_agent_base.agent.agent_builder import AgentBuilder
from magnum_agent_base.config.config_manager import ConfigManager
from magnum_agent_base.tools.custom_tool import CustomTool
from magnum_agent_base.tools.higher_order_tool import HigherOrderTool
from magnum_agent_base.tools.mcp_server_registry import MCPServerRegistry

from magnum_todo_agent.custom_tools.meeting_transcript.loom_tools import LoomTools
from magnum_todo_agent.custom_tools.meeting_transcript.zoom_tools import ZoomTools
from magnum_todo_agent.custom_tools.notes.obsidian_tools import ObsidianTools
from magnum_todo_agent.custom_tools.todo.todoist_tools import TodoistTools
from magnum_todo_agent.higher_order_tools.calendar.clockwise_higher_order_tool import (
    ClockwiseHigherOrderTool,
)
from magnum_todo_agent.higher_order_tools.calendar.google_calendar_higher_order_tool import (
    GoogleCalendarHigherOrderTool,
)
from magnum_todo_agent.higher_order_tools.chat.slack_higher_order_tool import (
    SlackHigherOrderTool,
)
from magnum_todo_agent.todo_mcp_server_registry import TodoMCPServerRegistry


class TodoAgentBuilder(AgentBuilder):
    def __init__(self, config_manager: ConfigManager):
        super().__init__(config_manager)

    def build(self) -> AgentBuilder:
        """Build the todo agent"""
        self._add_instructions()
        self._add_prompt_templates()
        self._add_mcp_servers_config()
        self._add_fastmcp_servers_config()
        self._add_custom_tools()
        self._add_higher_order_tools()
        return self

    def _add_instructions(self):
        # Set system prompts
        self.instructions_manager.put_from_file(
            "magnum_agent_instruction", "prompts/agent/MAGNUM_AGENT_INSTRUCTIONS.md"
        )
        self.instructions_manager.put_from_file(
            "todo_agent_instruction", "prompts/agent/TODO_AGENT_INSTRUCTIONS.md"
        )
        # Set tool instructions
        self.instructions_manager.put_from_file(
            "obsidian_notes_instructions",
            "prompts/tools/productivity/OBSIDIAN_NOTES_INSTRUCTIONS.md",
        )
        self.instructions_manager.put_from_file(
            "loom_meeting_assistant_instructions",
            "prompts/tools/productivity/LOOM_MEETING_ASSISTANT_INSTRUCTIONS.md",
        )
        self.instructions_manager.put_from_file(
            "zoom_meeting_assistant_instructions",
            "prompts/tools/productivity/ZOOM_MEETING_ASSISTANT_INSTRUCTIONS.md",
        )
        self.instructions_manager.put_from_file(
            "slack_assistant_instructions",
            "prompts/tools/productivity/SLACK_ASSISTANT_INSTRUCTIONS.md",
        )

    def _add_prompt_templates(self):
        self.instructions_manager.put_from_file(
            "slack_assistant_prompt_template",
            "prompt_templates/tools/productivity/SLACK_ASSISTANT_PROMPT_TEMPLATE.md",
        )
        self.instructions_manager.put_from_file(
            "loom_meeting_assistant_prompt_template",
            "prompt_templates/tools/productivity/LOOM_MEETING_ASSISTANT_PROMPT_TEMPLATE.md",
        )
        self.instructions_manager.put_from_file(
            "zoom_meeting_assistant_prompt_template",
            "prompt_templates/tools/productivity/ZOOM_MEETING_ASSISTANT_PROMPT_TEMPLATE.md",
        )
        self.instructions_manager.put_from_file(
            "obsidian_notes_prompt_template",
            "prompt_templates/tools/productivity/OBSIDIAN_NOTES_PROMPT_TEMPLATE.md",
        )

    def _add_mcp_servers_config(self):
        mcp_server_registry = MCPServerRegistry()
        todo_mcp_server_registry = TodoMCPServerRegistry(self.config_manager)
        mcp_servers_config = [
            mcp_server_registry.get_search_mcp_server(),
            todo_mcp_server_registry.get_todoist_mcp_server(),
        ]
        self.add_mcp_servers_config(mcp_servers_config)

    def _add_fastmcp_servers_config(self):
        mcp_server_registry = MCPServerRegistry()
        todo_mcp_server_registry = TodoMCPServerRegistry(self.config_manager)
        fastmcp_servers_config = [
            mcp_server_registry.get_datetime_mcp_server(),
            todo_mcp_server_registry.get_google_calendar_fastmcp_server(),
            todo_mcp_server_registry.get_clockwise_fastmcp_server(),
            todo_mcp_server_registry.get_slack_fastmcp_server(),
        ]
        self.add_mcp_servers_config(fastmcp_servers_config)

    def _add_custom_tools(self):
        self.custom_tools: list[CustomTool] = [
            TodoistTools(),
            ObsidianTools(
                config_manager=self.config_manager,
                instructions_manager=self.instructions_manager,
                model_manager=self.model_manager,
            ),
            LoomTools(
                config_manager=self.config_manager,
                instructions_manager=self.instructions_manager,
                model_manager=self.model_manager,
            ),
            ZoomTools(
                config_manager=self.config_manager,
                instructions_manager=self.instructions_manager,
                model_manager=self.model_manager,
            ),
        ]

    def _add_higher_order_tools(self):
        self.higher_order_tools: list[HigherOrderTool] = [
            GoogleCalendarHigherOrderTool(),
            ClockwiseHigherOrderTool(),
            SlackHigherOrderTool(
                config_manager=self.config_manager,
                instructions_manager=self.instructions_manager,
                model_manager=self.model_manager,
            ),
        ]
