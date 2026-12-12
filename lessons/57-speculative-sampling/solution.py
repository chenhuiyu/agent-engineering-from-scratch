def correction(p,q):
    import math
    if not p or len(p)!=len(q) or any(not math.isfinite(x) or x<0 for x in (*p,*q)) or not all(math.isclose(sum(x),1,abs_tol=1e-9) for x in (p,q)):
        raise ValueError("invalid distributions")
    return [min(a,b) for a,b in zip(p,q)],[max(0,a-b) for a,b in zip(p,q)]
