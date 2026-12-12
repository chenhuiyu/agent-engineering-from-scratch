def gae(rewards,values,done,gamma,lam):
    if len(values)!=len(rewards)+1 or len(done)!=len(rewards) or not (0<=gamma<=1 and 0<=lam<=1):
        raise ValueError("invalid trajectory")
    out=[0.0]*len(rewards)
    a=0
    for t in reversed(range(len(rewards))):
        m=not done[t]
        delta=rewards[t]+gamma*m*values[t+1]-values[t]
        a=delta+gamma*lam*m*a
        out[t]=a
    return out
