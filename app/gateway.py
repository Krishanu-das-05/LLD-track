
def cached_generate(cache, provider, model, prompt, now):
    key = (model, prompt)
    result = cache.get(key, now)
    if result is not None:
        return result
    response = provider.generate(prompt)
    cache.put(key, response, now)
    return response
    