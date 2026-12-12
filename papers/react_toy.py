"""ReAct feedback component: synthetic, deterministic, not a paper reproduction."""
import json

def trial(target, adaptive, limit=2):
    shelf = "A"
    trace = []
    for _ in range(limit):
        found = shelf == target
        trace.append((shelf, found))
        if found:
            return True, trace
        if adaptive:
            shelf = "B" if shelf == "A" else "A"
    return False, trace

def experiment():
    tasks = ["A","B","B","A"]
    return {str(a): {str(n): sum(trial(t,a,n)[0] for t in tasks)/len(tasks)
                     for n in (0,1,2)} for a in (False,True)}

def verify():
    r = experiment()
    assert r["False"] == {"0":0,"1":.5,"2":.5}
    assert r["True"] == {"0":0,"1":.5,"2":1}
    assert trial("C",True,2)[0] is False
    assert trial("B",True,0) == (False,[])

if __name__ == "__main__":
    verify()
    print(json.dumps(experiment(),indent=2))
