def align(window,events):
    import math
    start,end=window
    if not all(math.isfinite(x) for x in (start,end)) or end<=start:raise ValueError("invalid window")
    out=[]
    for key,a,b in events:
        if not all(math.isfinite(x) for x in (a,b)) or b<=a:raise ValueError("invalid event")
        overlap=min(end,b)-max(start,a)
        if overlap>0:out.append((key,overlap))
    return sorted(out,key=lambda x:(-x[1],x[0]))
