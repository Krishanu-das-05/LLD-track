from app.cache import ResponseCache
from app.gateway import cached_generate
from app.providers import FakeProvider

class FakeProvider:
    def __init__(self):
        self.calls = 0

    def generate(self, prompt):
        self.calls += 1
        return f"fake answer to: {prompt}"


def test_second_identical_request_hits_the_cache():
    cache = ResponseCache()
    provider = FakeProvider()

    first = cached_generate(cache, provider, "gpt", "hello", 0)
    second = cached_generate(cache, provider, "gpt", "hello", 0)

    assert first == second
    assert provider.calls == 1

def test_different_prompt_calls_provider_again():
    cache = ResponseCache()
    provider = FakeProvider()

    first = cached_generate(cache, provider, "gpt", "hello", 0)
    second = cached_generate(cache, provider, "gpt", "world", 0)

    assert first != second
    assert provider.calls == 2
