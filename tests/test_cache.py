from app.cache import ResponseCache

def test_miss_returns_none():
    cache = ResponseCache()
    assert cache.get(("gpt", "hello")) is None

def test_put_then_get():
    cache = ResponseCache()
    cache.put(("gpt", "hello"), "world")
    assert cache.get(("gpt", "hello")) == "world"
    
def test_different_model_is_a_different_entry():
    cache = ResponseCache()
    cache.put(("gpt", "hello"), "gpt says hi")
    cache.put(("claude", "hello"), "claude says hi")
    assert cache.get(("gpt", "hello")) == "gpt says hi"
    assert cache.get(("claude", "hello")) == "claude says hi"

def test_lru_is_dropped():
    cache = ResponseCache(max_size=2)
    cache.put("a", 1)
    cache.put("b", 2)
    cache.get("a")
    cache.put("c", 3)

    assert cache.get("b") is None
    assert cache.get("a") == 1
    assert cache.get("c") == 3
    