from fastapi import FastAPI
from pydantic import BaseModel
from app.cache import ResponseCache
from app.providers import make_provider
import time
from app.gateway import cached_generate

cache = ResponseCache()
provider = make_provider("fake")

class ChatRequest(BaseModel):
    model: str
    prompt: str


app = FastAPI()

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/chat")
def chat(request: ChatRequest):
    answer = cached_generate(cache, provider, request.model, request.prompt, time.time())
    return {"answer": answer}
    


    