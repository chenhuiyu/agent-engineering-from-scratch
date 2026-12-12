class Budget:
    def __init__(self, limit):
        raise NotImplementedError
    def reserve(self, key, max_cost):
        raise NotImplementedError
    def settle(self, key, actual):
        raise NotImplementedError("Implement this lab")
