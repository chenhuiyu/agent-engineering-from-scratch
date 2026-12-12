"""Your implementation goes here. See README.md for the contract."""
class Memory:
    def __init__(self, path=":memory:"):
        raise NotImplementedError
    def put(self,user,key,value): raise NotImplementedError
    def get(self,user,key): raise NotImplementedError
    def delete(self,user,key): raise NotImplementedError
    def close(self): raise NotImplementedError
