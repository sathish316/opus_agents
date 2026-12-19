# Agent Skills

Set `skills.enabled` to true in your Opus YAML config. Set `skills.directory`
to a trusted absolute path or start Opus from the project root to use
`.agents/skills`. Both AgentRunner and AgentBuilder.build_agent register
skills. For a standalone PydanticAI agent use
`SkillTool(directory).initialize_tools(agent)` from
`opus_agent_base.tools.skill_tool`.

Each direct subdirectory contains a [SKILL.md](https://agentskills.io/specification)
with YAML name (matching the directory) and description. Only these two fields
enter the initial prompt. For example, `load_skill("code2spec")` returns the full
file, including optional metadata. A second request can read
`scripts/list_commits.py`, references or text assets by relative path.
Scripts are never executed by this tool. Optional allowed-tools metadata
does not grant permissions. Review the entire directory before enabling it.
Instructions can influence agent actions and any readable text file inside
a skill can be sent to the model. Restart after editing the catalog.
