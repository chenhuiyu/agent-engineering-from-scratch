def choose(history):
    import math
    if not history or any(not math.isfinite(r) or not 0<=r<=1 for arm in history for r in arm):
        raise ValueError("invalid rewards")
    for i,arm in enumerate(history):
        if not arm:return i
    t=sum(map(len,history))
    return max(range(len(history)),key=lambda i:(sum(history[i])/len(history[i])+math.sqrt(2*math.log(t)/len(history[i])),-i))
