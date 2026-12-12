class Cache:
    def add(self,namespace,tokens):
        raise NotImplementedError
    def reused(self,namespace,tokens):
        raise NotImplementedError
