def schedule(queues,quantum):
    from collections import deque
    if type(quantum) is not int or quantum<1 or any(type(c) is not int or c<1 for q in queues.values() for c in q):raise ValueError("invalid jobs")
    q={k:deque(v) for k,v in queues.items()};credit=dict.fromkeys(q,0);out=[]
    active=sorted(k for k,v in q.items() if v)
    while active:
        # Jump idle rounds when no head can fit after one quantum.
        jump=max(1,min((q[k][0]-credit[k]+quantum-1)//quantum for k in active))
        for k in active:
            credit[k]+=jump*quantum
            while q[k] and q[k][0]<=credit[k]:
                c=q[k].popleft();credit[k]-=c;out.append((k,c))
        active=[k for k in active if q[k]]
    return out
