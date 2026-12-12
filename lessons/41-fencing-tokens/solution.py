class Lease:
    def __init__(self):
        self.token, self.until, self.last = 0, float("-inf"), float("-inf")

    def acquire(self, now, ttl):
        import math
        if not math.isfinite(now) or not math.isfinite(ttl) or ttl <= 0 or now < self.last:
            raise ValueError("invalid monotonic time or ttl")
        if not math.isfinite(now + ttl):
            raise ValueError("invalid expiry")
        self.last = now
        if now < self.until:
            return None
        self.token += 1
        self.until = now + ttl
        return self.token

class Sink:
    def __init__(self):
        self.highest, self.value = 0, None

    def write(self, token, value):
        if type(token) is not int or token <= 0 or token < self.highest:
            return False
        self.highest, self.value = token, value
        return True
