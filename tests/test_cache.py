from app.cache import ResponseCache

def test_miss_returns_none():
    cache = ResponseCache()
    assert cache.get(("gpt", "hello"), 0) is None

def test_put_then_get():
    cache = ResponseCache()
    cache.put(("gpt", "hello"), "world", 0)
    assert cache.get(("gpt", "hello"), 0) == "world"
    
def test_different_model_is_a_different_entry():
    cache = ResponseCache()
    cache.put(("gpt", "hello"), "gpt says hi", 0)
    cache.put(("claude", "hello"), "claude says hi", 0)
    assert cache.get(("gpt", "hello"), 0) == "gpt says hi"
    assert cache.get(("claude", "hello"), 0) == "claude says hi"

def test_lru_is_dropped():
    cache = ResponseCache(max_size=2)
    cache.put("a", 1, 0)
    cache.put("b", 2, 0)
    cache.get("a", 0)
    cache.put("c", 3, 0)

    assert cache.get("b", 0) is None
    assert cache.get("a", 0) == 1
    assert cache.get("c", 0) == 3

def test_entry_expires_after_ttl():
    cache = ResponseCache(ttl=60)
    cache.put("a", 1, 0)
    assert cache.get("a", 59) == 1
    assert cache.get("a", 60) is None

    