import math
from collections import Counter
def rank(query,docs,k):
    if k<0: raise ValueError('k')
    tokens={i:d.lower().split() for i,d in docs.items()}; n=len(tokens)
    if not n: return []
    avg=sum(map(len,tokens.values()))/n or 1; q=set(query.lower().split()); scores={}
    df={t:sum(t in v for v in tokens.values()) for t in q}
    for i,words in tokens.items():
        c=Counter(words); norm=1.2*(.25+.75*len(words)/avg)
        scores[i]=sum(math.log1p((n-df[t]+.5)/(df[t]+.5))*c[t]*2.2/(c[t]+norm) for t in q)
    return sorted(scores,key=lambda i:(-scores[i],i))[:k]
