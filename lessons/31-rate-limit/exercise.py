class Bucket:
    def __init__(self, capacity, rate, now=0):
        raise NotImplementedError
    def take(self, cost, now):
        raise NotImplementedError("Implement this lab")
