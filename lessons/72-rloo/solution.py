def rloo(rewards):
    import math
    r=list(rewards)
    if len(r)<2 or not all(math.isfinite(x) for x in r):raise ValueError("need finite group")
    total=math.fsum(r)
    return [x-(total-x)/(len(r)-1) for x in r]
