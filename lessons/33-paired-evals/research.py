import random,statistics

def interval(old,new,paired,draws=2000):
    if len(old)!=len(new) or not old:raise ValueError("unpaired")
    rng=random.Random(42)
    n=len(old)
    values=[]
    for _ in range(draws):
        i=rng.choices(range(n),k=n)
        j=i if paired else rng.choices(range(n),k=n)
        values.append(statistics.mean(new[b]-old[a] for a,b in zip(i,j)))
    values.sort()
    return [values[int(.025*draws)],values[min(draws-1,int(.975*draws))]]

def experiment():
    old=[1]*80+[0]*20
    new=[1]*77+[0]*3+[1]*5+[0]*15
    d=[b-a for a,b in zip(old,new)]
    return {"delta":statistics.mean(d),"wins":d.count(1),"losses":d.count(-1),
            "paired_ci":interval(old,new,True),"independent_ci":interval(old,new,False)}

def verify():
    r=experiment()
    assert abs(r["delta"]-.02)<1e-12
    assert r["wins"]==5 and r["losses"]==3
    assert interval([1,0],[1,0],True)==[0,0]

if __name__=="__main__":
    import json
    verify()
    print(json.dumps(experiment(),indent=2))
