def select_tests(changed,tests,budget):
    import math
    if not math.isfinite(budget) or budget<0 or any(not math.isfinite(c) or c<=0 for c,_ in tests.values()):raise ValueError("invalid cost")
    missing=set(changed);pool=dict(tests);chosen=[]
    while missing:
        feasible=[name for name,(c,covered) in pool.items() if c<=budget and missing&covered]
        if not feasible:break
        name=min(feasible,key=lambda t:(-len(missing&pool[t][1])/pool[t][0],t))
        cost,covered=pool.pop(name);budget-=cost;missing-=covered;chosen.append(name)
    return chosen,missing
