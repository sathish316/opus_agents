from unittest.mock import AsyncMock, Mock, patch

import pytest
import requests


def test_todoist_credentials(monkeypatch):
    from opus_todo_agent.custom_tools.todo.todoist_client import TodoistClient

    monkeypatch.delenv("TODOIST_API_KEY", raising=False)
    with pytest.raises(ValueError, match="TODOIST_API_KEY"):
        TodoistClient()
    monkeypatch.setenv("TODOIST_API_KEY", "fake")
    with patch("requests.get") as get:
        get.side_effect = requests.Timeout("timeout")
        with pytest.raises(ValueError, match="timeout"):
            TodoistClient()._make_request("https://example.invalid")
        assert get.call_args.kwargs["headers"]["Authorization"] == "Bearer fake"


def test_task_selection():
    from opus_todo_agent.helper.todo.todoist_helper import TodoistHelper
    from opus_todo_agent.models.todo.todoist_models import CompletedTask, Task

    helper = TodoistHelper()
    tasks = [Task("write", "1", "x", "url"), Task("read", "2", "y", "url")]
    assert helper.pick_random_tasks([], 1) == []
    assert helper.pick_random_tasks(tasks, 3) == tasks
    assert helper.pick_random_tasks(tasks, 1)[0] in tasks
    assert helper.get_unique_project_ids_from_tasks(tasks) == ["x", "y"]
    for task in [tasks[0], CompletedTask("write", "1", "x", "2026-02-01")]:
        assert task.with_project_name("work").project_name == "work"
        assert task.project_name == ""


@pytest.mark.asyncio
async def test_google_calendar(monkeypatch):
    from opus_todo_agent.helper.calendar.google_calendar_helper import (
        GoogleCalendarHelper,
    )

    monkeypatch.setenv("GOOGLE_USER_EMAIL", "me@example.org")
    helper = GoogleCalendarHelper()
    call = AsyncMock(return_value={"data": ["Events\nStandup\n\nReview"]})
    helper.fastmcp_client_helper.call_fastmcp_tool = call
    meetings = await helper.get_meetings_for_date_range(None, "start", "end")
    assert [m.summary for m in meetings] == ["Standup", "Review"]
    assert call.call_args.args[2]["user_google_email"] == "me@example.org"


@pytest.mark.asyncio
async def test_clockwise_calendar():
    from opus_todo_agent.helper.calendar.clockwise_calendar_helper import (
        ClockwiseCalendarHelper,
    )

    helper = ClockwiseCalendarHelper()
    call = AsyncMock(return_value={"data": ['{"events":[{"title":"Review"}]}']})
    helper.fastmcp_client_helper.call_fastmcp_tool = call
    meetings = await helper.get_clockwise_meetings_for_date_range(
        None, "2026-01-01", "2026-01-02"
    )
    assert meetings[0].eventJson["title"] == "Review"
    window = call.call_args.args[2]["query"]["timeRangeSearch"]["includeRanges"][0]
    assert window["startTime"] == "2026-01-01T00:00:00Z"


def test_slack_channels():
    from opus_todo_agent.helper.chat.slack_helper import SlackHelper

    config = Mock()
    config.get_setting.return_value = {"engineering": ["dev"], "sales": ["leads"]}
    helper = SlackHelper()
    assert helper.get_channels_for_team(config, "engineerin") == ["dev"]
    assert helper.get_channels_for_project(config, "sales") == ["leads"]
    config.get_setting.return_value = {}
    assert helper.get_channels_for_team(config, "unknown") == []
