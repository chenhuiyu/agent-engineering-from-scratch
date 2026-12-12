import random,statistics,math

def advantages(rewards):
    m=statistics.mean(rewards)
    s=statistics.pstdev(rewards)
    return [(r-m)/(s+1e-8) for r in rewards]

def experiment():
    rng=random.Random(42)
    rows=[]
    for p in (.1,.5,.9):
        for g in (2,4,8,16):
            zero=0
            trials=4000
            for _ in range(trials):
                r=[int(rng.random()<p) for _ in range(g)]
                zero+=int(min(r)==max(r))
            rows.append({"p":p,"group":g,"observed_zero":zero/trials,
                         "expected_zero":p**g+(1-p)**g,"rollouts":trials*g})
    return {"example":advantages([0,0,0,1]),"rows":rows}

def verify():
    assert abs(sum(advantages([0,0,0,1])))<1e-8
    assert advantages([1,1,1,1])==[0,0,0,0]
    for row in experiment()["rows"]:
        assert abs(row["observed_zero"]-row["expected_zero"])<.04

if __name__=="__main__":
    import json
    verify()
    print(json.dumps(experiment(),indent=2))
