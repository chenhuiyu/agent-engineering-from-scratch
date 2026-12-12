import math
class Bucket:
    def __init__(self,capacity,rate,now=0):
        if not all(map(math.isfinite,[capacity,rate,now])) or capacity<=0 or rate<=0: raise ValueError('policy')
        self.capacity=capacity; self.rate=rate; self.time=now; self.tokens=capacity
    def take(self,cost,now):
        if not all(map(math.isfinite,[cost,now])) or cost<=0 or now<self.time: raise ValueError('request')
        self.tokens=min(self.capacity,self.tokens+(now-self.time)*self.rate); self.time=now
        if self.tokens<cost: return False
        self.tokens-=cost; return True
