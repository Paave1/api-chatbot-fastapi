# API Chatbot (FastAPI + OpenAI)

Minimal FastAPI chatbot with a `/chat` endpoint.
Keeps short conversation context in memory and is easy to deploy.

## Features
- **FastAPI + Uvicorn**
- **In-memory conversation context** per `session_id`
- **Works with OpenAI API** (or any OpenAI-compatible endpoint)
- **Config via `.env`** and `requirements.txt`
- **CORS** configurable via `CORS_ALLOW_ORIGINS`

## Quickstart
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
# Create .env and set OPENAI_API_KEY
uvicorn app:app --reload --port 8000
```

### Request
```
POST /chat
{
  "session_id": "demo-user",
  "message": "Hello!",
  "system": "You are a helpful assistant."
}
```

### Response
```
{
  "reply": "...",
  "tokens": 123
}
```

## Environment
Create `.env` with:
```
OPENAI_API_KEY=sk-...
OPENAI_BASE_URL=  # optional, e.g. https://api.openai.com/v1 or compatible
OPENAI_MODEL=gpt-4o-mini
MAX_HISTORY_MESSAGES=6
CORS_ALLOW_ORIGINS=*  # comma-separated list of origins
```

## Endpoints
- `GET /health` → simple health check
- `POST /chat` → returns assistant reply and token usage

## Notes
- Defaults to OpenAI's `gpt-4o-mini`. Change the model via `.env`.
