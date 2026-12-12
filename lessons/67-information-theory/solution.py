def information(p,q):
    import math
    if not p or len(p)!=len(q) or any(not math.isfinite(x) or x<0 for x in (*p,*q)) or not all(math.isclose(sum(v),1,abs_tol=1e-9) for v in (p,q)):
        raise ValueError("invalid distributions")
    entropy=-sum(x*math.log(x) for x in p if x>0)
    if any(x>0 and y==0 for x,y in zip(p,q)):return entropy,math.inf
    return entropy,sum(x*(math.log(x)-math.log(y)) for x,y in zip(p,q) if x>0)
