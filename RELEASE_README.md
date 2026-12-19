# Releasing opus-agent-base

The workflow publishes the framework only. The TODO agent and workspace CLI
remain local workspace packages. Run commands from the repository root.

## Maintainer TODOs

- [ ] Confirm ownership or availability of `opus-agent-base` on PyPI and enable 2FA.
- [ ] Create the GitHub environment `pypi`, require reviewer approval where
      available and restrict deployments to tags matching `opus-agent-base-v*`.
- [ ] On PyPI configure a Trusted Publisher (pending publisher for a new
      project) for owner `sathish316`, repository `opus_agents`, workflow
      `release.yml`, environment `pypi`. No API token is required.
- [ ] Merge the workflow into the default branch before publishing a release.

## Each release

- [ ] Choose an unused version and update both `opus_agent_base/pyproject.toml`
      and `opus_agent_base/src/opus_agent_base/__init__.py`. Review dependencies,
      license and release notes. Run tests and check a clean build locally.

```bash
uv build --no-sources --package opus-agent-base --out-dir dist
uvx twine check --strict dist/*
uv run --isolated --no-project --with dist/*.whl python -c 'import opus_agent_base'
```

- [ ] Publish a GitHub release from the reviewed commit with a matching
      tag such as `opus-agent-base-v0.1.0`. Publishing a prerelease with a
      matching tag also uploads to production PyPI.
- [ ] Review the build artifact and approve the deployment. PyPI files
      cannot be overwritten. Use a fresh version for any corrections.
- [ ] Verify from another project with `uv add opus-agent-base==0.1.0`
      (substitute the released version) and `uv run opus-agent-base --help` after placing a reviewed copy of
      `opus-config.sample.yml` at `~/.opusai/opus-config.yml`.
