import itertools,random,statistics

def greedy(items,budget):
    selected=[]
    for name,c,v in sorted(items,key=lambda x:(-x[2]/x[1],x[0])):
        if c<=budget:
            selected.append((name,c,v))
            budget-=c
    return sum(x[2] for x in selected),[x[0] for x in selected]

def exact(items,budget):
    dp=[(0,()) for _ in range(budget+1)]
    for name,c,v in items:
        for b in range(budget,c-1,-1):
            candidate=(dp[b-c][0]+v,dp[b-c][1]+(name,))
            if candidate[0]>dp[b][0]:dp[b]=candidate
    return dp[budget][0],list(dp[budget][1])

def experiment():
    example=[("A",6,12),("B",5,9),("C",5,9)]
    rng=random.Random(42)
    gaps=[]
    for _ in range(100):
        items=[(str(i),rng.randint(1,10),rng.randint(1,20)) for i in range(12)]
        g=greedy(items,20)[0]
        e=exact(items,20)[0]
        gaps.append(e-g)
    return {"example_greedy":greedy(example,10),
            "example_exact":exact(example,10),
            "mean_utility_gap":statistics.mean(gaps),"nonoptimal_cases":sum(g>0 for g in gaps)}

def verify():
    r=experiment()
    assert r["example_greedy"][0]==12 and r["example_exact"][0]==18
    items=[("x",2,3),("y",3,5),("z",4,7)]
    for b in range(10):
        brute=max(sum(x[2] for x in group) for k in range(4)
                  for group in itertools.combinations(items,k) if sum(x[1] for x in group)<=b)
        assert exact(items,b)[0]==brute

if __name__=="__main__":
    import json
    verify()
    print(json.dumps(experiment(),indent=2))
