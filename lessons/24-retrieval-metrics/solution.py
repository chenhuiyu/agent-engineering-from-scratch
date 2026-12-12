import math
def metrics(ids,relevant,k):
    if k<=0 or any(type(v) is not int or v<0 for v in relevant.values()): raise ValueError('labels')
    positives={i for i,v in relevant.items() if v>0}
    if not positives: raise ValueError('empty ground truth')
    ids=list(dict.fromkeys(ids))[:k]; gains=[relevant.get(i,0) for i in ids]
    dcg=lambda g:sum((2**v-1)/math.log2(j+2) for j,v in enumerate(g))
    return {'recall':len(set(ids)&positives)/len(positives),'rr':next((1/(j+1) for j,v in enumerate(gains) if v),0),'ndcg':dcg(gains)/dcg(sorted(relevant.values(),reverse=True)[:k])}
