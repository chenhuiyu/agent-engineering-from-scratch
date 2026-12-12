def merge_step(corpus):
    from collections import Counter
    pairs=Counter()
    for word,n in corpus.items():
        if type(n) is not int or n<1:raise ValueError("invalid count")
        for p in zip(word,word[1:]):pairs[p]+=n
    if not pairs:return None,dict(corpus)
    pair=min(pairs,key=lambda p:(-pairs[p],p))
    result=Counter()
    for word,n in corpus.items():
        out=[];i=0
        while i<len(word):
            if tuple(word[i:i+2])==pair:
                out.append("".join(pair));i+=2
            else:
                out.append(word[i]);i+=1
        result[tuple(out)]+=n
    return pair,dict(result)
