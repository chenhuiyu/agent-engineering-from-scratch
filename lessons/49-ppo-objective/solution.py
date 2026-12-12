def objective(ratio,advantage,epsilon):
    import math
    if not all(math.isfinite(x) for x in (ratio,advantage,epsilon)) or ratio<0 or not 0<=epsilon<1:
        raise ValueError("invalid surrogate inputs")
    clipped=max(1-epsilon,min(1+epsilon,ratio))
    return min(ratio*advantage,clipped*advantage)
