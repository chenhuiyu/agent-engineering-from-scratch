def schedule(lengths,capacity,continuous):
    if type(capacity) is not int or capacity<1 or any(type(n) is not int or n<1 for n in lengths):
        raise ValueError("invalid workload")
    if not continuous:
        out=[];t=0
        for i in range(0,len(lengths),capacity):
            group=lengths[i:i+capacity]
            out.extend(t+n for n in group)
            t+=max(group)
        return out
    import heapq
    slots=[0]*capacity
    heapq.heapify(slots);out=[]
    for n in lengths:
        end=heapq.heappop(slots)+n
        out.append(end);heapq.heappush(slots,end)
    return out
