"""Discover trusted Agent Skills and load instructions on demand."""

import logging
import re
from pathlib import Path

import yaml

from opus_agent_base.tools.custom_tool import CustomTool

logger = logging.getLogger(__name__)


class SkillTool(CustomTool):
    def __init__(self, directory: str = ".agents/skills"):
        super().__init__("Agent Skills", "skills")
        self.root = Path(directory).expanduser().resolve()
        self.catalog = {}
        for path in sorted(self.root.glob("*/SKILL.md")):
            name = path.parent.name
            try:
                if path.parent.is_symlink():
                    raise ValueError("linked skill directory")
                metadata, _ = self._parse(name)
                description = metadata.get("description")
                if (
                    metadata.get("name") != name
                    or len(name) > 64
                    or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name)
                    or not isinstance(description, str)
                    or not description.strip()
                    or len(description) > 1024
                ):
                    raise ValueError("invalid name or description")
                self.catalog[name] = description.strip()
            except (OSError, ValueError, RuntimeError, yaml.YAMLError) as exc:
                logger.warning("Skipping skill %s: %s", path, exc)

    def _read(self, name: str, resource: str) -> str:
        folder = self.root / name
        relative = Path(resource)
        if relative.is_absolute() or ".." in relative.parts or folder.is_symlink():
            raise ValueError("Invalid skill path")
        path = (folder / relative).resolve(strict=True)
        if not path.is_relative_to(folder) or not path.is_file():
            raise ValueError("Invalid skill file")
        return path.read_text(encoding="utf-8")

    def _parse(self, name: str):
        text = self._read(name, "SKILL.md")
        match = re.match(r"\A---[ \t]*\n(.*?)^---[ \t]*(?:\n|$)", text, re.M | re.S)
        if not match:
            raise ValueError("Missing YAML frontmatter")
        metadata = yaml.safe_load(match[1])
        if not isinstance(metadata, dict):
            raise ValueError("Invalid YAML frontmatter")
        return metadata, text[match.end() :]

    def load_skill(self, name: str, resource: str = "SKILL.md") -> str:
        """Load instructions or read a UTF-8 file relative to a skill directory."""
        if name not in self.catalog:
            raise ValueError("Unknown skill")
        return self._read(name, resource)

    def initialize_tools(self, agent):
        if not self.catalog:
            return
        catalog = "\n".join(f"- {k}: {v}" for k, v in self.catalog.items())

        @agent.system_prompt
        def available_skills() -> str:
            return (
                "Use load_skill(name) when a skill matches the task. Follow its "
                "instructions and use load_skill(name, resource) for referenced "
                "files relative to that skill. Available skills:\n" + catalog
            )

        agent.tool_plain(self.load_skill)
