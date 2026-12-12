import math,random

def state(block):
    m=max(s for s,v in block)
    return m,sum(math.exp(s-m) for s,v in block),sum(math.exp(s-m)*v for s,v in block)

def merge(a,b):
    ma,la,ua=a
    mb,lb,ub=b
    m=max(ma,mb)
    x,y=math.exp(ma-m),math.exp(mb-m)
    return m,x*la+y*lb,x*ua+y*ub

def tiled(pairs,size):
    acc=None
    for i in range(0,len(pairs),size):
        local=state(pairs[i:i+size])
        acc=local if acc is None else merge(acc,local)
    return acc[2]/acc[1]

def experiment():
    rng=random.Random(42)
    pairs=[(rng.uniform(-1000,1000),rng.uniform(-10,10)) for _ in range(1024)]
    ref=state(pairs)
    reference=ref[2]/ref[1]
    return {"worked":tiled([(1000,2),(999,4)],1),
            "reference":reference,"blocks":[{"size":b,"error":abs(tiled(pairs,b)-reference)}
            for b in (1,4,16,64,256,1024)]}

def verify():
    r=experiment()
    assert abs(r["worked"]-2.53788284273999)<1e-10
    assert all(x["error"]<1e-10 for x in r["blocks"])
    a,b,c=state([(100,2)]),state([(99,4)]),state([(101,3)])
    x,y=merge(merge(a,b),c),merge(a,merge(b,c))
    assert math.isclose(x[2]/x[1],y[2]/y[1],abs_tol=1e-12)

if __name__=="__main__":
    import json
    verify()
    print(json.dumps(experiment(),indent=2))
