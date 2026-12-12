from collections import defaultdict
def fuse(rankings,k,c=60):
    if k<0 or c<=0: raise ValueError('policy')
    scores=defaultdict(float)
    for ids in rankings:
        for rank,i in enumerate(dict.fromkeys(ids),1): scores[i]+=1/(c+rank)
    return sorted(scores,key=lambda i:(-scores[i],i))[:k]
