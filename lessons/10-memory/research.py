EVENTS=[("permanent","en",None),("session","zh","s1"),
        ("permanent","zh",None),("delete",None,None)]
QUERIES=[(1,"s1","en"),(2,"s1","zh"),(2,"s2","en"),
         (3,"s2","zh"),(4,"s2",None)]

def retrieve(events,session,policy):
    if policy=="latest":
        return events[-1][1] if events else None
    permanent=None
    overrides={}
    for kind,value,scope in events:
        if kind=="permanent":permanent=value
        elif kind=="session":overrides[scope]=value
        elif kind=="delete":
            permanent=None
            overrides.clear()
    return overrides.get(session,permanent)

def experiment():
    out={}
    for policy in ("latest","scoped"):
        rows=[{"prefix":n,"session":s,"expected":y,"prediction":retrieve(EVENTS[:n],s,policy)}
              for n,s,y in QUERIES]
        out[policy]={"accuracy":sum(r["expected"]==r["prediction"] for r in rows)/len(rows),"rows":rows}
    return out

def verify():
    r=experiment()
    assert r["latest"]["accuracy"]==.8
    assert r["scoped"]["accuracy"]==1
    assert retrieve(EVENTS,"s1","scoped") is None

if __name__=="__main__":
    import json
    verify()
    print(json.dumps(experiment(),indent=2))
