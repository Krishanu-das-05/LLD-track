import pytest
from app.providers import LLMProvider, FakeProvider, OpenAIProvider, AnthropicProvider, make_provider

def test_base_class_cannot_be_created():
    with pytest.raises(TypeError):
        LLMProvider()

def test_each_provider_includes_the_prompt():
    providers = [FakeProvider(), OpenAIProvider(), AnthropicProvider()]
    for provider in providers:
        answer = provider.generate("hello")
        assert "hello" in answer

def test_make_provider_returns_the_right_class():
    provider = make_provider("openai")
    assert isinstance(provider, OpenAIProvider)
    provider = make_provider("fake")
    assert isinstance(provider, FakeProvider)
    provider = make_provider("anthropic")
    assert isinstance(provider, AnthropicProvider)

def test_make_provider_rejects_unknown_name():
    with pytest.raises(ValueError): make_provider("bogus")

