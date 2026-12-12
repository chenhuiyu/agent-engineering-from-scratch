def maxsim(query,doc):
    import math
    if not query or not doc or not query[0]:
        raise ValueError("empty vectors")
    dim=len(query[0])
    if any(len(v)!=dim or not all(math.isfinite(x) for x in v) for v in [*query,*doc]):
        raise ValueError("invalid dimensions")
    return sum(max(sum(a*b for a,b in zip(q,d)) for d in doc) for q in query)
