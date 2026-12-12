class Cache:
    def __init__(self):
        self.entries={}
    def add(self,namespace,tokens):
        t=tuple(tokens)
        self.entries.setdefault(namespace,set()).add(t)
    def reused(self,namespace,tokens):
        t=tuple(tokens);best=0
        for old in self.entries.get(namespace,()):
            n=0
            for a,b in zip(old,t):
                if a!=b:break
                n+=1
            best=max(best,n)
        return best
