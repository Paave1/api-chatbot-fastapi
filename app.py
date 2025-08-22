import os
from typing import Dict, List, Optional
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_BASE_URL = os.getenv("OPENAI_BASE_URL") or None
MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
MAX_HISTORY = int(os.getenv("MAX_HISTORY_MESSAGES", "6"))
CORS_ALLOW_ORIGINS = os.getenv("CORS_ALLOW_ORIGINS", "*")

_client_kwargs: Dict[str, Optional[str]] = {"api_key": OPENAI_API_KEY}
if OPENAI_BASE_URL:
    _client_kwargs["base_url"] = OPENAI_BASE_URL
client = OpenAI(**_client_kwargs)

app = FastAPI(title="API Chatbot")
allow_origins = [o.strip() for o in CORS_ALLOW_ORIGINS.split(",")] if CORS_ALLOW_ORIGINS else ["*"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=allow_origins,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatRequest(BaseModel):
    session_id: str
    message: str
    system: Optional[str] = "You are a helpful assistant."

class ChatResponse(BaseModel):
    reply: str
    tokens: int

# In-memory chat history (for demo purposes)
HISTORY: Dict[str, List[Dict[str, str]]] = {}

@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    if not OPENAI_API_KEY:
        raise HTTPException(status_code=500, detail="Server is not configured with OPENAI_API_KEY")

    history = HISTORY.setdefault(req.session_id, [])
    history = history[-MAX_HISTORY:]
    messages = [{"role": "system", "content": req.system}] + history + [{"role": "user", "content": req.message}]

    try:
        resp = client.chat.completions.create(model=MODEL, messages=messages)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Upstream provider error: {exc}") from exc

    reply = resp.choices[0].message.content
    tokens = resp.usage.total_tokens if getattr(resp, "usage", None) else 0

    HISTORY[req.session_id] = (history + [
        {"role": "user", "content": req.message},
        {"role": "assistant", "content": reply},
    ])[-MAX_HISTORY:]
    return ChatResponse(reply=reply, tokens=tokens)


@app.get("/health")
def health() -> Dict[str, str]:
    return {"status": "ok"}
