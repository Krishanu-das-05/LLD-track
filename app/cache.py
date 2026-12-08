class ResponseCache:
    def __init__(self):
        self.store = {}

    def get(self, key):
        if key in self.store:
            return self.store[key]
        return None
    
    def put(self, key, value):
        self.store[key] = value

        
