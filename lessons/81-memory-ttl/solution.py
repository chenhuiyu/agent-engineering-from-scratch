class Memory:
    def __init__(self):
        self.data={};self.last=float("-inf")
    def clock(self,now):
        import math
        if not math.isfinite(now) or now<self.last:raise ValueError("invalid clock")
        self.last=now
    def put(self,key,value,now,ttl):
        import math
        if not math.isfinite(ttl) or ttl<=0 or not math.isfinite(now+ttl):raise ValueError("invalid ttl")
        self.clock(now);self.data[key]=(value,now+ttl)
    def get(self,key,now):
        self.clock(now)
        row=self.data.get(key)
        if row is None or now>=row[1]:return None
        return row[0]
