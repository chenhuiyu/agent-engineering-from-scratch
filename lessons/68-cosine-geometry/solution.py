def cosine(u,v):
    import math
    if not u or len(u)!=len(v) or not all(math.isfinite(x) for x in (*u,*v)):
        raise ValueError("invalid vectors")
    a=max(map(abs,u));b=max(map(abs,v))
    if not a or not b:raise ValueError("zero vector")
    x=[z/a for z in u];y=[z/b for z in v]
    return max(-1.,min(1.,sum(i*j for i,j in zip(x,y))/(math.hypot(*x)*math.hypot(*y))))
