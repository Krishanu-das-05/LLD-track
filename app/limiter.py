import threading

class TokenBucket:
    def __init__(self, capacity, rate, now):
        self.capacity = capacity
        self.rate = rate
        self.tokens = capacity
        self.last_refill = now
        self.lock = threading.Lock()

    def allow(self, now):
        with self.lock:
            tokens = min(self.capacity, self.tokens + (now - self.last_refill) * self.rate)
            if tokens >= 1:
                self.tokens = tokens - 1
                self.last_refill = now
                return True
            return False