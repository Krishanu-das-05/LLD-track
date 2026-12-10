from abc import ABC, abstractmethod

class LLMProvider(ABC):
    @abstractmethod
    def generate(self, prompt):
        ...

class FakeProvider(LLMProvider):
    def __init__(self):
        self.calls = 0

    def generate(self, prompt):
        self.calls += 1
        return f"Fake answer to: {prompt}"

class OpenAIProvider(LLMProvider):
    def generate(self, prompt):
        return f"[openai] {prompt}"

class AnthropicProvider:
    def generate(self, prompt):
        return f"[anthropic] {prompt}"

def make_provider(name):
    if name == "fake":
        return FakeProvider()
    elif name == "openai":
        return OpenAIProvider()
    elif name == "anthropic":
        return AnthropicProvider()
    else:
        raise ValueError(f"unknown provider: {name}")
