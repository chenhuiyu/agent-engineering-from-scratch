def returns(rewards, done, gamma, bootstrap=0):
    if len(rewards)!=len(done) or not 0<=gamma<=1:
        raise ValueError("invalid trajectory")
    out=[]
    g=bootstrap
    for r,d in zip(reversed(rewards),reversed(done)):
        g=r+gamma*(not d)*g
        out.append(g)
    return out[::-1]
