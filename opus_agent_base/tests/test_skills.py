from pathlib import Path
from unittest.mock import Mock

import pytest
from opus_agent_base.tools.custom_tools_manager import CustomToolsManager
from opus_agent_base.tools.skill_tool import SkillTool
from pydantic_ai import Agent


@pytest.fixture
def skills(tmp_path):
    folder = tmp_path / "demo"
    folder.mkdir()
    (folder / "SKILL.md").write_text(
        "---\nname: demo\ndescription: Example\nlicense: MIT\n---\nPrivate body"
    )
    (folder / "references").mkdir()
    (folder / "references/info.md").write_text("details")
    return SkillTool(tmp_path)


def test_progressive_disclosure(skills):
    agent = Mock()
    skills.initialize_tools(agent)
    prompt = agent.system_prompt.call_args.args[0]()
    assert "demo: Example" in prompt and "Private body" not in prompt
    agent.tool_plain.assert_called_once_with(skills.load_skill)
    assert "Private body" in skills.load_skill("demo")
    assert skills.load_skill("demo", "references/info.md") == "details"


def test_project_skill():
    root = Path(__file__).resolve().parents[2]
    tool = SkillTool(root / ".agents/skills")
    assert "code2spec" in tool.catalog
    tool.initialize_tools(Agent("test"))
    assert "Reverse" in tool.load_skill("code2spec")


@pytest.mark.parametrize("path", ["../secret", "/etc/passwd", "link"])
def test_confines_resources(skills, path):
    (skills.root / "demo/link").symlink_to(__file__)
    with pytest.raises(ValueError):
        skills.load_skill("demo", path)


def test_unknown_and_malformed(skills):
    for name, data in [("bad", "---\n[\n---"), ("other", "missing")]:
        folder = skills.root / name
        folder.mkdir()
        (folder / "SKILL.md").write_text(data)
    tool = SkillTool(skills.root)
    assert list(tool.catalog) == ["demo"]
    with pytest.raises(ValueError):
        tool.load_skill("../other")


@pytest.mark.parametrize("enabled", [True, False])
def test_manager_opt_in(skills, enabled):
    config = Mock()
    config.get_setting.side_effect = [enabled, skills.root]
    agent = Mock()
    CustomToolsManager(config, None, None, agent).initialize_tools([])
    assert agent.tool_plain.called is enabled
