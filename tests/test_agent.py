import pytest

from demo_ai_agent.agent import GeminiAgent


def test_empty_prompt_is_rejected(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    agent = GeminiAgent()

    with pytest.raises(ValueError, match="cannot be empty"):
        agent.generate("  ")
