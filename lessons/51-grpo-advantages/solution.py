def advantages(rewards,eps=1e-8):
    import math,statistics
    r=list(rewards)
    if not r or not all(math.isfinite(x) for x in r) or not math.isfinite(eps) or eps<=0:
        raise ValueError("invalid rewards")
    mean=statistics.mean(r)
    std=statistics.pstdev(r)
    return [(x-mean)/(std+eps) for x in r]
