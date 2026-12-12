class Lease:
    def acquire(self, now, ttl):
        raise NotImplementedError

class Sink:
    def __init__(self):
        self.value = None

    def write(self, token, value):
        raise NotImplementedError
