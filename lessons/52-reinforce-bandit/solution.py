def train(seed,steps,lr,baseline=0):
    import random,math
    if type(steps) is not int or steps<0 or not math.isfinite(lr) or lr<=0 or not math.isfinite(baseline):
        raise ValueError("invalid training settings")
    rng=random.Random(seed)
    theta=0.
    def sigmoid(x):
        return 1/(1+math.exp(-x)) if x>=0 else math.exp(x)/(1+math.exp(x))
    for _ in range(steps):
        p=sigmoid(theta)
        a=int(rng.random()<p)
        theta+=lr*(a-baseline)*(a-p)
    return sigmoid(theta)
