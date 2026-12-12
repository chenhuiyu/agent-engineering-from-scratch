def select(candidates,budget):
    import math,itertools
    if type(budget) is not int or budget<1:raise ValueError("invalid budget")
    best=None
    for a,s in itertools.islice(candidates,budget):
        if not math.isfinite(s):raise ValueError("invalid score")
        if best is None or s>best[1]:best=(a,s)
    return best
