import math,random
def bootstrap(base,candidate,draws=1000,seed=0):
    if not base or len(base)!=len(candidate) or draws<1 or any(v not in (0,1) for v in [*base,*candidate]): raise ValueError('samples')
    d=[b-a for a,b in zip(base,candidate)]; n=len(d); rng=random.Random(seed)
    samples=sorted(sum(rng.choice(d) for _ in range(n))/n for _ in range(draws))
    q=lambda p:samples[max(0,math.ceil(p*draws)-1)]
    return sum(d)/n,(q(.025),q(.975))
