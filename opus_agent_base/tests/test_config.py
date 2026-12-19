from datetime import datetime
from unittest.mock import Mock, patch

import pytest

from opus_agent_base.common.datetime_helper import DatetimeHelper
from opus_agent_base.config.config_command_manager import ConfigCommandManager
from opus_agent_base.config.config_manager import ConfigManager
from opus_agent_base.config.nested_config_manager import NestedConfigManager


def test_missing_config(tmp_path):
    with pytest.raises(FileNotFoundError):
        ConfigManager(tmp_path, "missing.yml")


def test_command_round_trip(tmp_path):
    (tmp_path / "config.yml").write_text("debug: {enabled: false}")
    config = ConfigManager(tmp_path, "config.yml")
    commands = ConfigCommandManager(config, Mock())
    commands.handle_config_command(["set", "debug.label", "two", "words"])
    saved = ConfigManager(tmp_path, "config.yml")
    assert saved.get_setting("debug.label") == "two words"
    assert saved.get_setting("debug.enabled", True) is False
    assert saved.delete_setting("debug.label")
    assert ConfigManager(tmp_path, "config.yml").get_setting("debug.label") is None


def test_nested_replace_and_delete():
    helper = NestedConfigManager()
    data = {"a": 1}
    keys = ["a", "b"]
    helper.set_nested_value(data, keys, 0)
    assert helper.get_nested_value(data, keys, 42) == 0
    assert helper.delete_nested_key(data, keys)
    assert not helper.delete_nested_key(data, keys)
    assert helper.get_nested_value(data, keys, 42) == 42


def test_week_boundary():
    with patch("opus_agent_base.common.datetime_helper.datetime") as clock:
        clock.now.return_value = datetime(2025, 1, 5)
        dates = DatetimeHelper()
        assert dates.get_last_week_daterange() == ("2024-12-23", "2024-12-30")
        assert dates.get_current_week_daterange() == ("2024-12-30", "2025-01-06")
