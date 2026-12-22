import json, os
from fastapi import FastAPI
from fastapi.responses import FileResponse
from pydantic import BaseModel
import httpx

app = FastAPI()
LLM_API_KEY = os.getenv("LLM_API_KEY", "")
LLM_BASE_URL = os.getenv("LLM_BASE_URL", "https://openrouter.ai/api/v1/chat/completions")
LLM_MODEL = os.getenv("LLM_MODEL", "openai/gpt-4o-mini")

def load_characters():
    with open("characters.json", "r", encoding="utf-8") as f:
        return json.load(f)

class ChatReq(BaseModel):
    character_id: str
    messages: list[dict]
    init_data: str = ""

@app.get("/")
def home():
    return FileResponse("index.html")

@app.get("/api/characters")
def get_characters():
    return load_characters()

@app.post("/api/chat")
async def chat(req: ChatReq):
    chars = {c["id"]: c for c in load_characters()}
    char = chars.get(req.character_id)
    if not char:
        return {"reply": "الشخصية غير موجودة."}

    payload = {
        "model": LLM_MODEL,
        "messages": [{"role": "system", "content": char["system_prompt"]}, *req.messages[-12:]],
        "temperature": 0.8,
    }
    async with httpx.AsyncClient(timeout=30) as client:
        r = await client.post(
            LLM_BASE_URL,
            headers={"Authorization": f"Bearer {LLM_API_KEY}"},
            json=payload,
        )
        data = r.json()
    reply = data["choices"][0]["message"]["content"]
    return {"reply": reply}
