from unittest.mock import Mock, patch

import pytest


def test_transcript_prompt(tmp_path):
    from opus_todo_agent.helper.meeting_transcript.meeting_assistant_helper import (
        MeetingAssistantHelper,
    )

    file = tmp_path / "meeting.txt"
    file.write_text("one two three")
    helper = MeetingAssistantHelper()
    transcript = helper.read_transcript_from_file(file)
    with patch("tiktoken.get_encoding") as encoding:
        encoding.return_value.encode.side_effect = str.split
        encoding.return_value.decode.side_effect = " ".join
        assert helper.preprocess_transcript(transcript, 2) == "one two"
        assert helper.preprocess_transcript(transcript, 0) == transcript
    agent = Mock()
    agent.run_sync.return_value.output = "answer"
    assert (
        helper.ask_transcript(agent, "{context}: {question}", transcript, "why")
        == "answer"
    )
    agent.run_sync.assert_called_once_with("one two three: why")


def test_notes():
    from opus_todo_agent.background_jobs.notes.obsidian_indexer import ObsidianIndexer
    from opus_todo_agent.custom_tools.notes.obsidian_rag import ObsidianRAG

    config = Mock()
    config.get_setting.return_value = [{"vault_name": "work", "num_results": 2}]
    with pytest.raises(AssertionError, match="missing"):
        ObsidianIndexer(config, "missing")
    with patch("chromadb.PersistentClient"), patch.object(ObsidianRAG, "_init_agent"):
        rag = ObsidianRAG(config, "work", Mock(), Mock())
        rag.collection.query.return_value = {"documents": [["first", "second"]]}
        assert rag.retrieve_notes("test") == "first\n----------\nsecond"
        rag.collection.query.assert_called_once_with(query_texts=["test"], n_results=2)


@pytest.mark.asyncio
async def test_productivity_tool_registration(monkeypatch):
    from opus_todo_agent.todo_agent_builder import TodoAgentBuilder

    monkeypatch.setenv("TODOIST_API_KEY", "fake")
    monkeypatch.setenv("TODOIST_API_TOKEN", "token")
    config = Mock()
    settings = {
        "mcp_config.productivity.chat.slack.auth_method": "xoxp",
        "notes.obsidian.default_vault_name": "work",
        "notes.obsidian.vault_configurations": [{"vault_name": "work"}],
    }
    config.get_setting.side_effect = settings.get
    builder = TodoAgentBuilder(config).add_instructions_manager(Mock())
    builder.model_manager = Mock()
    builder.model_manager.get_model.return_value = "test"
    builder.instructions_manager.get.return_value = "instructions"
    with patch("chromadb.PersistentClient"):
        builder.build()
    servers = {server.name: server for server in builder.mcp_servers_config}
    assert servers["todoist"].mcp_server_config["env"]["TODOIST_API_TOKEN"] == "token"
    assert {tool.name for tool in builder.custom_tools} == {
        "loom",
        "zoom",
        "obsidian",
        "todoist",
    }
    agent = Mock()
    for tool in builder.custom_tools:
        agent.tool.reset_mock()
        tool.initialize_tools(agent)
        assert agent.tool.called, tool.name
    assert len(builder.higher_order_tools) == 3
    for tool in builder.higher_order_tools:
        agent.tool.reset_mock()
        await tool.initialize_tools(agent, Mock())
        assert agent.tool.called, tool.name
