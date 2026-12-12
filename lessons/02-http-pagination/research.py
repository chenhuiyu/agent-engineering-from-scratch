def collect(mode, page_size=2):
    original=[10,20,30,40]
    current=original[:]
    out=[]
    cursor=None
    offset=0
    requests=0
    while True:
        source=original if mode=="snapshot" else current
        if mode=="offset":
            page=source[offset:offset+page_size]
        else:
            page=[x for x in source if cursor is None or x>cursor][:page_size]
        requests+=1
        if not page:break
        out.extend(page)
        cursor=page[-1]
        offset+=len(page)
        if requests==1:current.insert(0,5)
    return {"items":out,"duplicates":len(out)-len(set(out)),
            "missing_snapshot":sorted(set(original)-set(out)),
            "missing_final":sorted(set(current)-set(out)),
            "requests":requests}

def experiment():
    return {m:collect(m) for m in ("offset","keyset","snapshot")}

def verify():
    r=experiment()
    assert r["offset"]["duplicates"]==1
    assert r["keyset"]["duplicates"]==0
    assert r["snapshot"]["items"]==[10,20,30,40]
    assert r["keyset"]["missing_final"]==[5]

if __name__=="__main__":
    import json
    verify()
    print(json.dumps(experiment(),indent=2))
