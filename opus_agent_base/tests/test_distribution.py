from importlib.metadata import version

import opus_agent_base


def test_installed_framework_version():
    assert version("opus-agent-base") == opus_agent_base.__version__
