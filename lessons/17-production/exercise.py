"""Your implementation goes here. See README.md for the contract."""
class Breaker:
    def __init__(self, threshold=2, cooldown=10, clock=None):
        raise NotImplementedError
    def call(self, fn): raise NotImplementedError
