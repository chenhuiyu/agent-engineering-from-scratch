class Budget:
    def __init__(self,limit):
        if type(limit) is not int or limit<0: raise ValueError('limit')
        self.limit=limit; self.spent=0; self.pending={}; self.done=set()
    def reserve(self,key,max_cost):
        if key in self.pending or key in self.done or type(max_cost) is not int or max_cost<0: raise ValueError('reservation')
        if self.spent+sum(self.pending.values())+max_cost>self.limit: return False
        self.pending[key]=max_cost; return True
    def settle(self,key,actual):
        if key not in self.pending or type(actual) is not int or not 0<=actual<=self.pending[key]: raise ValueError('settlement')
        del self.pending[key]; self.done.add(key); self.spent+=actual
