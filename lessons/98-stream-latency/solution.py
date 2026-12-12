def latency(start,times):
    import math
    times=list(times)
    if not all(math.isfinite(x) for x in [start,*times]) or times and (times[0]<start or any(b<a for a,b in zip(times,times[1:]))):raise ValueError("invalid timestamps")
    if not times:return None,None,None
    elapsed=times[-1]-start
    return times[0]-start,(times[-1]-times[0])/(len(times)-1) if len(times)>1 else None,len(times)/elapsed if elapsed>0 else None
