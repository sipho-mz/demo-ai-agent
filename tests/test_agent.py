import json
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from demo_ai_agent.agent import GeminiAgent
from demo_ai_agent.project_search import search_project_files


def test_empty_prompt_is_rejected(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    agent = GeminiAgent()

    with pytest.raises(ValueError, match="cannot be empty"):
        agent.plan_travel("  ")


def test_project_search_finds_profile_but_skips_secrets(tmp_path):
    data_directory = tmp_path / "data"
    data_directory.mkdir()
    (data_directory / "travel_profile.md").write_text(
        "Wednesday afternoon, budget GBP 80", encoding="utf-8"
    )
    (tmp_path / ".env").write_text("GEMINI_API_KEY=not-for-search", encoding="utf-8")
    (tmp_path / "credentials.json").write_text("private", encoding="utf-8")
    credential_directory = tmp_path / "credentials"
    credential_directory.mkdir()
    (credential_directory / "notes.txt").write_text("private note", encoding="utf-8")

    results = search_project_files("Wednesday schedule budget", tmp_path)

    assert "travel_profile.md" in results
    assert "GEMINI_API_KEY" not in results
    assert "credentials.json" not in results
    assert "private note" not in results


def test_travel_plan_uses_local_search_and_stops_after_five_rounds(tmp_path):
    data_directory = tmp_path / "data"
    data_directory.mkdir()
    (data_directory / "travel_profile.md").write_text(
        "Wednesday afternoon, budget GBP 80", encoding="utf-8"
    )
    tool_call = SimpleNamespace(
        type="function_call",
        name="search_project_files",
        id="search-call-1",
        arguments={"query": "Wednesday budget"},
    )
    interactions = [
        SimpleNamespace(id="interaction-1", steps=[tool_call], output_text="")
    ] + [
        SimpleNamespace(id=f"interaction-{round_number}", steps=[], output_text="Final draft")
        for round_number in range(2, 6)
    ]
    create_interaction = Mock(side_effect=interactions)
    agent = GeminiAgent.__new__(GeminiAgent)
    agent.model = "test-model"
    agent.project_root = tmp_path
    agent.system_prompt = "Travel concierge instructions"
    agent.client = SimpleNamespace(
        interactions=SimpleNamespace(create=create_interaction)
    )

    answer = agent.plan_travel("Plan Wednesday afternoon")

    assert answer == "Final draft"
    assert create_interaction.call_count == 5
    second_request = create_interaction.call_args_list[1].kwargs
    assert second_request["previous_interaction_id"] == "interaction-1"
    function_result = json.loads(second_request["input"][0]["result"][0]["text"])
    assert "travel_profile.md" in function_result["result"]
    assert "GBP 80" in function_result["result"]
