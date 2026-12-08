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
    cache.put(("gpt", "hello"), "world")
    cache.put(("claude", "hello"), "world")
    assert cache.get(("gpt", "hello")) == "world"
    assert cache.get(("claude", "hello")) == "world"