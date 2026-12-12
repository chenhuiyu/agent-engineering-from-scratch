def search(tree,start,width,depth):
    if type(width) is not int or width<1 or type(depth) is not int or depth<0:
        raise ValueError("invalid search budget")
    beam=[(0,(start,))]
    for _ in range(depth):
        candidates=[(s+w,p+(v,)) for s,p in beam for v,w in tree.get(p[-1],[])]
        beam=sorted(candidates,key=lambda x:(-x[0],x[1]))[:width]
        if not beam:return None
    return beam[0]
