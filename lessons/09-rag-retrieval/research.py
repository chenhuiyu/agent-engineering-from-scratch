import re,statistics
DOCS={"a":("return window 30 days",{"return"}),
      "b":("shipping delivery 5 days",{"shipping"}),
      "c":("refund processed after inspection",{"refund"}),
      "d":("exchange store credit",{"exchange"})}
QUERIES=[("return window",{"a"},{"return"}),
         ("delivery",{"b"},{"shipping"}),
         ("reimbursement status",{"c"},{"refund"}),
         ("return and reimbursement",{"a","c"},{"return","refund"})]
ALIASES={"reimbursement":"refund"}

def words(text,rewrite):
    w=re.findall(r"[a-z]+",text.lower())
    return {ALIASES.get(t,t) if rewrite else t for t in w}

def rank(query,rewrite,k):
    q=words(query,rewrite)
    return sorted(DOCS,key=lambda d:(-len(q&words(DOCS[d][0],False)),d))[:k]

def experiment():
    result={}
    for rewrite in (False,True):
        for k in (1,2):
            rows=[]
            for q,relevant,required in QUERIES:
                found=rank(q,rewrite,k)
                facts=set().union(*(DOCS[d][1] for d in found))
                rows.append({"query":q,"retrieved":found,"recall":len(relevant&set(found))/len(relevant),
                             "all_evidence":required<=facts})
            result[f"rewrite={rewrite},k={k}"]={"mean_recall":statistics.mean(r["recall"] for r in rows),
                   "evidence_coverage":statistics.mean(r["all_evidence"] for r in rows),"rows":rows}
    return result

def verify():
    assert rank("reimbursement status",True,1)==["c"]
    r=experiment()
    assert r["rewrite=True,k=2"]["evidence_coverage"]==1
    assert r["rewrite=False,k=1"]["evidence_coverage"]<1

if __name__=="__main__":
    import json
    verify()
    print(json.dumps(experiment(),indent=2))
