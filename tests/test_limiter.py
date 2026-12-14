from app.limiter import TokenBucket
import threading

def test_threads_cannot_overspend():
    bucket = TokenBucket(capacity=10, rate=0, now=0)
    results = []

    def worker():
        results.append(bucket.allow(0))

    threads = [threading.Thread(target=worker) for _ in range(100)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    assert results.count(True) == 10

def empty(bucket):
    for _ in range(3):
        bucket.allow(0)

def test_burst_then_refused():
    bucket = TokenBucket(capacity=3, rate=1, now=0)
    assert bucket.allow(0) is True
    assert bucket.allow(0) is True
    assert bucket.allow(0) is True
    assert bucket.allow(0) is False

def test_refill_after_two_seconds():
    bucket = TokenBucket(capacity=3, rate=1, now=0)
    empty(bucket)
    assert bucket.allow(2) is True
    assert bucket.allow(2) is True
    assert bucket.allow(2) is False

def test_long_wait_is_capped():
    bucket = TokenBucket(capacity=3, rate=1, now=0)
    empty(bucket)
    assert bucket.allow(1000) is True
    assert bucket.allow(1000) is True
    assert bucket.allow(1000) is True
    assert bucket.allow(1000) is False

def test_half_a_token_is_not_enough():
    bucket = TokenBucket(capacity=3, rate=1, now=0)
    empty(bucket)
    assert bucket.allow(0.5) is False

def test_higher_rate():
    bucket = TokenBucket(capacity=5, rate=2, now=0)
    for _ in range(5):
        assert bucket.allow(0) is True
    assert bucket.allow(0) is False
    assert bucket.allow(1) is True
    assert bucket.allow(1) is True
    assert bucket.allow(1) is False