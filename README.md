# Demo AI Agent

A small Python AI agent using Google's Gemini API.

## Setup

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
Copy-Item .env.example .env
```

Add your Gemini API key to `.env`, then run:

```powershell
demo-ai-agent
```

Run tests:

```powershell
pytest
```

## Privacy

The `.env` file, credentials, API keys, local data, virtual environments, and common secrets are ignored by Git. Never commit real credentials. Review files before pushing with `git status` and `git diff --cached`.
