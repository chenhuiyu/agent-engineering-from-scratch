def rank(rows,half_life,weights):
    import math
    if not math.isfinite(half_life) or half_life<=0 or len(weights)!=3 or any(not math.isfinite(w) or w<0 for w in weights) or sum(weights)<=0:
        raise ValueError("invalid ranking settings")
    scored=[]
    for i,r,importance,age in rows:
        if not all(math.isfinite(x) for x in (r,importance,age)) or not 0<=r<=1 or not 0<=importance<=1 or age<0:raise ValueError("invalid signals")
        score=weights[0]*r+weights[1]*importance+weights[2]*2**(-age/half_life)
        scored.append((-score,i))
    return [i for _,i in sorted(scored)]
