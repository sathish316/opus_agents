# Opus Agents

Python framework for building AI agents and tools on top of PydanticAI and
FastMCP, plus OpusTodoAgent, a bundled agent for calendar, chat, todo lists,
notes and meeting transcripts. [README.md](README.md) has the overview.

## Layout

- `opus_agent_base/`: the framework (agent builder, CLI, config, models, prompts,
  tools).
- `opus_todo_agent/`: the bundled agent. It and `opus_agent_base` are the uv
  workspace members; `main.py` is the `opus-agents` command that runs them.
- `example_deepwork_agent/`: a sample agent, outside the workspace.
- `docs/GUIDE_*.md`: how to add each kind of tool, and an agent. Read the matching
  guide before adding one.
- `openspec/specs/`: what each capability is specified to do. Check the spec
  before changing behaviour it covers.

## Commands

Needs Python 3.12+ and uv.

```sh
uv sync --extra dev                    # install, with ruff, pytest and pre-commit
uv run pre-commit install              # once per clone
uv run pre-commit run --files <files>  # lint and format what you changed
uv run pytest
uv run opus-agents --help
```

- There are no tests on this branch yet. pytest looks in `opus_agent_base/tests` and
  `opus_todo_agent/tests`, so put new ones there.
- Older files still have ruff findings and aren't formatted. Keep those fixes out
  of unrelated changes.
- The agent reads `~/.opusai/opus-config.yml`; start from `opus-config.sample.yml`.
  Running it calls a real model, so it needs `OPENAI_API_KEY` or
  `ANTHROPIC_API_KEY`. `uv run opus-agents --admin` works without keys.

## Conventions

- Tools extend `CustomTool`, `HigherOrderTool` or `MetaTool` from
  `opus_agent_base.tools`, and are added to an agent through its builder.
- `uv.lock` and `*.json` are gitignored; a JSON file the repo needs has to be
  added with `git add -f`.
- Branch from `develop` and open pull requests into it.
- `CLAUDE.md` is a link to this file.

## Agent skills

Skills live in `.agents/skills`, and `.claude/skills` is a symlink to it.
`.agents/skills.yaml` lists the shared ones: the pstack skills (start with
`poteto-mode`, which picks the right workflow for a task), the `pdlc-*` product
development skills, and `ponytail-review` for reviewing a change before a PR.

They come from git repos pinned as submodules in `.agents/skills-repos`, which
`git clone --recurse-submodules` leaves out. After cloning, and after editing
`.agents/skills.yaml`, run `.agents/install-skills.sh`. Don't edit files under
`.agents/skills-repos`: change a source's `ref` in `.agents/skills.yaml` instead.
A skill made for this repo alone, such as `code2spec` or `openspec-*`, goes in
`.agents/skills/<name>/SKILL.md` as a normal folder. Skills that need per-repo
settings (the `pdlc-*` skills) keep them under `config:` in
`.agents/skills.yaml`, which is committed.
