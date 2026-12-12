def remaining(deadline,now,local_limit):
    import math
    if not all(math.isfinite(x) for x in (deadline,now,local_limit)) or local_limit<0:raise ValueError("invalid time")
    return max(0.,min(local_limit,deadline-now))
