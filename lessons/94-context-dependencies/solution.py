def pack(items,deps,budget):
    import math
    if type(budget) is not int or budget<0 or set(deps)-set(items) or any(p not in items for ps in deps.values() for p in ps) or any(type(c) is not int or c<=0 or not math.isfinite(v) or v<0 for c,v in items.values()):
        raise ValueError("invalid items")
    def closure(x):
        seen={x};stack=[x]
        while stack:
            for p in deps.get(stack.pop(),()):
                if p not in seen:seen.add(p);stack.append(p)
        return seen
    selected=set()
    while True:
        choices=[]
        for x in set(items)-selected:
            added=closure(x)-selected;c=sum(items[i][0] for i in added);v=sum(items[i][1] for i in added)
            if c<=budget and v>0:choices.append((-v/c,x,c,added))
        if not choices:break
        _,_,cost,added=min(choices,key=lambda x:(x[0],x[1]));selected|=added;budget-=cost
    return selected
