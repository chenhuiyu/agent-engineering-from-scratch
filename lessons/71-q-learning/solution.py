def q_update(old,reward,next_values,done,alpha,gamma):
    import math
    if not 0<alpha<=1 or not 0<=gamma<=1 or not all(math.isfinite(x) for x in (old,reward)):
        raise ValueError("invalid settings")
    if not done and (not next_values or not all(math.isfinite(x) for x in next_values)):
        raise ValueError("missing next values")
    target=reward if done else reward+gamma*max(next_values)
    return old+alpha*(target-old)
