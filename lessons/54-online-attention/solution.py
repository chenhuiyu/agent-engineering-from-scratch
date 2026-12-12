def attention(pairs):
    import math
    m=float("-inf");z=0.;u=None
    for s,v in pairs:
        v=list(v)
        if not math.isfinite(s) or not v or not all(math.isfinite(x) for x in v):
            raise ValueError("invalid score or value")
        if u is None:u=[0.]*len(v)
        if len(v)!=len(u):raise ValueError("dimension mismatch")
        nxt=max(m,s)
        a=math.exp(m-nxt);b=math.exp(s-nxt)
        z=a*z+b
        u=[a*x+b*y for x,y in zip(u,v)]
        m=nxt
    if u is None:raise ValueError("empty input")
    return [x/z for x in u]
