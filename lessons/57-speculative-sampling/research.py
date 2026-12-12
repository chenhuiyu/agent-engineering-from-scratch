import random,math

def draw(weights,rng):
    total=sum(weights)
    if total<=0:raise ValueError("zero mass")
    x=rng.random()*total
    acc=0.
    for i,w in enumerate(weights):
        acc+=w
        if x<acc:return i
    return max(i for i,w in enumerate(weights) if w>0)

def sample(p,q,rng):
    x=draw(q,rng)
    if rng.random()<min(1,p[x]/q[x]):
        return x,True
    return draw([max(a-b,0) for a,b in zip(p,q)],rng),False

def experiment():
    rng=random.Random(42)
    p=[.8,.2]
    rows=[]
    n=20000
    for q in ([.8,.2],[.5,.5],[.2,.8],[0,1]):
        zeros=accepted=0
        for _ in range(n):
            x,ok=sample(p,q,rng)
            zeros+=x==0
            accepted+=ok
        rows.append({"draft":q,"observed_p0":zeros/n,"observed_accept":accepted/n,
                     "expected_accept":sum(min(a,b) for a,b in zip(p,q))})
    return {"target":p,"trials":n,"rows":rows}

def verify():
    for r in experiment()["rows"]:
        assert abs(r["observed_p0"]-.8)<.02
        assert abs(r["observed_accept"]-r["expected_accept"])<.02
    assert sample([1,0],[0,1],random.Random(1))==(0,False)

if __name__=="__main__":
    import json
    verify()
    print(json.dumps(experiment(),indent=2))
