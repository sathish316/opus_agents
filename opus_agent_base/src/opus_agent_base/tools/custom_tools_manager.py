import logging

from opus_agent_base.common.logging_config import console_log
from opus_agent_base.tools.custom_tool import CustomTool
from opus_agent_base.tools.skill_tool import SkillTool

logger = logging.getLogger(__name__)


class CustomToolsManager:
    """
    Manager for custom tools
    """

    def __init__(self, config_manager, instructions_manager, model_manager, agent):
        self.config_manager = config_manager
        self.agent = agent
        self.instructions_manager = instructions_manager
        self.model_manager = model_manager

    def initialize_tools(self, custom_tools: list[CustomTool]):
        enabled = []
        if self.config_manager.get_setting("skills.enabled", False):
            directory = self.config_manager.get_setting(
                "skills.directory", ".agents/skills"
            )
            SkillTool(directory).initialize_tools(self.agent)
        for custom_tool in custom_tools:
            if self._is_mcp_enabled(custom_tool.config_key):
                custom_tool.initialize_tools(self.agent)
                logger.info(f"{custom_tool.name} Custom tool initialized")
                enabled.append(custom_tool.name)
            else:
                logger.info(f"{custom_tool.name} Custom tool not enabled")
        console_log(f"Enabled custom tool(s) for - {enabled}")
        logger.info("All Custom tools initialized")

    def _is_mcp_enabled(self, config_key: str):
        """
        Check if the Custom tool is enabled in a given config key.
        config_key is of the format "domain.category.tool"
        Examples of domain are: productivity
        Examples of category are: todo, calendar etc.
        Examples of tool are: todoist, google_calendar, slack etc.
        """
        return self.config_manager.get_setting(f"mcp_config.{config_key}.enabled")
