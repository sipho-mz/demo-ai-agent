import json
import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai

from .project_search import search_project_files


MAX_RESEARCH_ROUNDS = 5
GOOGLE_SEARCH_TOOL = {"type": "google_search"}
PROJECT_SEARCH_TOOL = {
    "type": "function",
    "name": "search_project_files",
    "description": (
        "Search readable text files inside the current project for travel profile details. "
        "Use this to find the local travel profile. This tool cannot access files outside "
        "the project or common credential files."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "query": {
                "type": "string",
                "description": "Words describing the profile information to find.",
            }
        },
        "required": ["query"],
    },
}

class GeminiAgent:
    """Travel concierge that combines a local profile with live web research."""

    def __init__(self, model: str | None = None, project_root: Path | None = None) -> None:
        load_dotenv()

        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise RuntimeError(
                "GEMINI_API_KEY is not set. Copy .env.example to .env and add your key."
            )

        self.model = model or os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
        self.project_root = (project_root or Path(__file__).resolve().parents[2]).resolve()
        prompt_path = self.project_root / "prompts" / "system.txt"
        self.system_prompt = prompt_path.read_text(encoding="utf-8")
        self.client = genai.Client(api_key=api_key)

    def plan_travel(self, prompt: str) -> str:
        if not prompt.strip():
            raise ValueError("Prompt cannot be empty.")

        tools = [GOOGLE_SEARCH_TOOL, PROJECT_SEARCH_TOOL]
        next_input = (
            f"Concierge instructions:\n{self.system_prompt}\n\n"
            f"Traveler's request:\n{prompt.strip()}\n\n"
            "Begin by searching the project for the local travel profile. Then research and "
            "refine a suitable plan using current web information."
        )
        previous_interaction_id = None
        local_search_calls = 0
        citations: dict[str, str] = {}
        answer = ""

        for round_number in range(1, MAX_RESEARCH_ROUNDS + 1):
            request = {
                "model": self.model,
                "input": next_input,
                "tools": tools,
            }
            if previous_interaction_id:
                request["previous_interaction_id"] = previous_interaction_id

            interaction = self.client.interactions.create(**request)
            previous_interaction_id = interaction.id
            self._collect_citations(interaction, citations)
            function_calls = [
                step
                for step in (getattr(interaction, "steps", None) or [])
                if getattr(step, "type", None) == "function_call"
            ]

            if function_calls:
                next_input = []
                for call in function_calls:
                    arguments = getattr(call, "arguments", None) or {}
                    if getattr(call, "name", None) == "search_project_files":
                        if local_search_calls >= MAX_RESEARCH_ROUNDS:
                            result = "The local project-search limit has been reached."
                        else:
                            local_search_calls += 1
                            query = str(arguments.get("query", ""))
                            result = search_project_files(query, self.project_root)
                    else:
                        result = "This tool is not available to the travel concierge."

                    next_input.append(
                        {
                            "type": "function_result",
                            "name": call.name,
                            "call_id": call.id,
                            "result": [
                                {"type": "text", "text": json.dumps({"result": result})}
                            ],
                        }
                    )
                answer = getattr(interaction, "output_text", None) or answer
                if round_number == MAX_RESEARCH_ROUNDS:
                    final_interaction = self.client.interactions.create(
                        model=self.model,
                        previous_interaction_id=previous_interaction_id,
                        input=next_input,
                        tools=[],
                    )
                    self._collect_citations(final_interaction, citations)
                    answer = getattr(final_interaction, "output_text", None) or answer
                    break
                continue

            answer = getattr(interaction, "output_text", None) or answer
            if round_number < MAX_RESEARCH_ROUNDS:
                next_input = (
                    f"Research and refinement round {round_number + 1} of "
                    f"{MAX_RESEARCH_ROUNDS}: review your previous proposal, verify current "
                    "details with the available search tools, and improve the itinerary. "
                    "Keep every hard budget, timing, accessibility, and dietary constraint."
                )

        if not answer:
            answer = "I couldn't produce a travel plan from the available information."
        if citations:
            source_lines = "\n".join(
                f"- [{title or url}]({url})" for url, title in citations.items()
            )
            answer = f"{answer.rstrip()}\n\nSources\n{source_lines}"
        return answer

    @staticmethod
    def _collect_citations(interaction, citations: dict[str, str]) -> None:
        for step in getattr(interaction, "steps", None) or []:
            if getattr(step, "type", None) != "model_output":
                continue
            for content in getattr(step, "content", None) or []:
                for annotation in getattr(content, "annotations", None) or []:
                    if getattr(annotation, "type", None) == "url_citation":
                        url = getattr(annotation, "url", None)
                        if url:
                            citations[url] = getattr(annotation, "title", None) or url
