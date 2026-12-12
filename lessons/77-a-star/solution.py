def astar(graph,start,goal,heuristic):
    import heapq,itertools,math
    if any(w<0 or not math.isfinite(w) for edges in graph.values() for _,w in edges):raise ValueError("invalid edge")
    if heuristic.get(goal,0)!=0 or any(not math.isfinite(h) for h in heuristic.values()):raise ValueError("invalid heuristic")
    seq=itertools.count();best={start:0};heap=[(heuristic.get(start,0),next(seq),0,(start,))]
    while heap:
        _,_,g,path=heapq.heappop(heap);u=path[-1]
        if g!=best[u]:continue
        if u==goal:return g,path
        for v,w in graph.get(u,()):
            n=g+w
            if n<best.get(v,math.inf):
                best[v]=n;heapq.heappush(heap,(n+heuristic.get(v,0),next(seq),n,path+(v,)))
    return None
