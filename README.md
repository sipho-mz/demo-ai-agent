# Travel Concierge Demo

A small Python travel concierge that reads a local travel profile, searches the web with Gemini, and refines an itinerary for up to five research rounds.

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

Try a request such as `Plan a relaxed culture-focused outing for my next free Wednesday afternoon.` The fictional profile is in `data/travel_profile.md`; update it with demo details to change the traveler's constraints.

Run tests:

```powershell
pytest
```

## Privacy

The `.env` file, credentials, API keys, local data, virtual environments, and common secrets are ignored by Git. The profile in `data/` is local and is sent to Gemini when the concierge searches it. Do not put real personal information in the profile unless you are comfortable sending it to the Gemini API. Never commit real credentials. Review files before pushing with `git status` and `git diff --cached`.

The only application tools are a project-scoped text-file search and Gemini's built-in Google Search. Local search skips hidden files, common credential filenames, virtual environments, and non-text files. The app does not access files outside the project or make bookings.
