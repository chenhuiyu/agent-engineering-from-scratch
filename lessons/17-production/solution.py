import time

class Breaker:
    def __init__(self,threshold=2,cooldown=10,clock=None):
        if threshold<1 or cooldown<0: raise ValueError("invalid policy")
        self.threshold,self.cooldown,self.clock=threshold,cooldown,clock or time.monotonic
        self.failures,self.opened=0,None
    def call(self,fn):
        if self.opened is not None and self.clock()-self.opened < self.cooldown: raise RuntimeError("circuit open")
        try: result=fn()
        except Exception:
            self.failures+=1
            if self.failures>=self.threshold: self.opened=self.clock()
            raise
        self.failures,self.opened=0,None
        return result
