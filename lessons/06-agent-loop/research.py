def run(observations, detector="progress", limit=8):
    history=[]
    previous=None
    repeated=0
    for step in range(limit):
        if history and history[-1][1]=="ready":
            return {"status":"success","calls":len(history)}
        action="poll"
        result=observations[min(step,len(observations)-1)]
        pair=(action,result) if detector=="progress" else action
        repeated=repeated+1 if pair==previous else 1
        history.append((action,result))
        previous=pair
        if (detector=="action" and repeated>=2) or (detector=="progress" and repeated>=3):
            return {"status":"stuck","calls":len(history)}
    return {"status":"budget","calls":len(history)}

def experiment():
    return {d:{case:run(obs,d) for case,obs in {
        "eventually_ready":["pending","pending","ready"],
        "never_ready":["pending"]}.items()}
        for d in ("none","action","progress")}

def verify():
    r=experiment()
    assert r["none"]["never_ready"]["calls"]==8
    assert r["action"]["eventually_ready"]["status"]=="stuck"
    assert r["progress"]["eventually_ready"]["status"]=="success"
    assert r["progress"]["never_ready"]["calls"]==3

if __name__=="__main__":
    import json
    verify()
    print(json.dumps(experiment(),indent=2))
