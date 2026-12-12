def cover(required,candidates,budget):
    if type(budget) is not int or budget<0 or any(type(cost) is not int or cost<=0 for cost,_ in candidates.values()):
        raise ValueError("invalid budget")
    left=set(required);remaining=dict(candidates);out=[]
    while left:
        feasible=[d for d,(c,f) in remaining.items() if c<=budget and left&f]
        if not feasible:break
        best=min(feasible,key=lambda d:(-len(left&remaining[d][1])/remaining[d][0],d))
        cost,facts=remaining.pop(best);budget-=cost;left-=facts;out.append(best)
    return out,left
