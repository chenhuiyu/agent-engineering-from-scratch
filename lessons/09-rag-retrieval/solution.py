import math

def norm(v):
    n = math.sqrt(sum(x*x for x in v))
    if not n: raise ValueError("zero vector")
    return n

def search(query, documents, k):
    if k < 0: raise ValueError("negative k")
    qn = norm(query)
    scores = []
    for doc, vec in documents.items():
        if len(vec) != len(query): raise ValueError("dimension mismatch")
        score = sum(a*b for a,b in zip(query,vec))/(qn*norm(vec))
        scores.append((score,doc))
    return [doc for _,doc in sorted(scores,key=lambda x:(-x[0],x[1]))[:k]]
