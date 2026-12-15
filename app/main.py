from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel
from app.cache import ResponseCache
from app.providers import make_provider
import time
from app.gateway import cached_generate
from app.limiter import TokenBucket
import threading

map_lock = threading.Lock()

cache = ResponseCache()
provider = make_provider("fake")

map_key = {}
VALID_KEYS = {"key1": "user1", "key2": "user2"}
done = {}

class ChatRequest(BaseModel):
    model: str
    prompt: str


app = FastAPI()

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/chat")
def chat(request: ChatRequest, x_api_key: str = Header(),
         idempotency_key: str | None = Header(default=None)):
    if x_api_key not in VALID_KEYS:
        raise HTTPException(status_code=401, detail="Invalid API key")

    if idempotency_key and (x_api_key, idempotency_key) in done:
        return done[(x_api_key, idempotency_key)]

    with map_lock:
        now = time.time()
        if x_api_key not in map_key:
            map_key[x_api_key] = TokenBucket(capacity=5, rate=1, now=now)
        bucket = map_key[x_api_key]
    if not bucket.allow(now):
        raise HTTPException(status_code=429, detail="Rate limit exceeded")

    answer = cached_generate(cache, provider, request.model, request.prompt, now)
    response = {"answer": answer}
    if idempotency_key:
        done[(x_api_key, idempotency_key)] = response
    return response


    


    