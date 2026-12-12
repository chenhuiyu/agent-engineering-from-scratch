def mmr(relevance,similarity,k,lam):
    import math
    if type(k) is not int or k<0 or not 0<=lam<=1 or any(not math.isfinite(v) or not 0<=v<=1 for v in [*relevance.values(),*similarity.values()]):
        raise ValueError("invalid input")
    remaining=set(relevance);chosen=[]
    while remaining and len(chosen)<k:
        def score(d):
            red=max((similarity.get(frozenset((d,s)),0) for s in chosen),default=0)
            return lam*relevance[d]-(1-lam)*red
        d=min(remaining,key=lambda x:(-score(x),x))
        chosen.append(d);remaining.remove(d)
    return chosen
