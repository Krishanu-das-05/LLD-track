from collections import OrderedDict

class ResponseCache:
    def __init__(self, ttl = 60, max_size=3):
        self.store = OrderedDict()
        self.max_size = max_size
        self.ttl = ttl

    def get(self, key, now):
        if key not in self.store:
            return None
        value, stored_at = self.store[key]
        if now - stored_at >= self.ttl:
            del self.store[key]
            return None
        self.store.move_to_end(key)
        return value
    
    def put(self, key, value, now):
        self.store[key] = (value, now)
        self.store.move_to_end(key)
        if len(self.store) > self.max_size:
            self.store.popitem(last=False)

        
