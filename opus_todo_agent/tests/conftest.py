import pytest
from opus_agent_base.config.config_manager import ConfigManager


@pytest.fixture(autouse=True)
def isolated_config(tmp_path, monkeypatch):
    # The productivity package imports the CLI, which reads config on import.
    config = tmp_path / "config.yml"
    config.write_text("{}")
    monkeypatch.setattr(ConfigManager, "CONFIG_DIR", tmp_path)
    monkeypatch.setattr(ConfigManager, "CONFIG_FILE", config)
