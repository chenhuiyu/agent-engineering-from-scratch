def ece(rows,bins):
    import math
    rows=list(rows)
    if type(bins) is not int or bins<1 or not rows:raise ValueError("invalid input")
    groups=[[] for _ in range(bins)]
    for p,y in rows:
        if type(y) is not bool or not math.isfinite(p) or not 0<=p<=1:raise ValueError("invalid sample")
        groups[min(int(p*bins),bins-1)].append((p,y))
    summary=[(len(g),sum(p for p,_ in g)/len(g),sum(y for _,y in g)/len(g)) for g in groups if g]
    return sum(n*abs(p-a) for n,p,a in summary)/len(rows),summary
