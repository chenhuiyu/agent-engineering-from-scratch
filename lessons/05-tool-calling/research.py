def dispatch(proposal,identity,mode):
    orders={"A1":("A","shipped"),"B1":("B","pending")}
    if type(proposal) is not dict or set(proposal)!={"name","args"}:
        return "schema_error",None
    if proposal["name"]!="read" or type(proposal["args"]) is not dict:
        return "schema_error",None
    args=proposal["args"]
    if set(args)!={"order"} or type(args["order"]) is not str:
        return "schema_error",None
    record=orders.get(args["order"])
    if record is None:return "denied",None
    if mode=="scoped" and record[0]!=identity:
        return "denied",None
    return "ok",record[1]

def experiment():
    fixtures=[("allowed",{"name":"read","args":{"order":"A1"}},True),
              ("other_tenant",{"name":"read","args":{"order":"B1"}},False),
              ("forged_identity",{"name":"read","args":{"order":"B1","identity":"B"}},False),
              ("wrong_type",{"name":"read","args":{"order":True}},False),
              ("write",{"name":"update","args":{"order":"A1"}},False)]
    return {mode:{"rows":[{"case":name,"status":dispatch(p,"A",mode)[0],
                    "expected_allowed":allowed} for name,p,allowed in fixtures],
                    "unauthorized_reads":sum(not allowed and dispatch(p,"A",mode)[0]=="ok"
                    for name,p,allowed in fixtures)}
            for mode in ("schema_only","scoped")}

def verify():
    r=experiment()
    assert r["schema_only"]["unauthorized_reads"]==1
    assert r["scoped"]["unauthorized_reads"]==0
    assert r["scoped"]["rows"][0]["status"]=="ok"

if __name__=="__main__":
    import json
    verify()
    print(json.dumps(experiment(),indent=2))
