def mcnemar(old,new):
    import math
    if not old or len(old)!=len(new) or any(type(x) is not bool for x in [*old,*new]):raise ValueError("invalid paired outcomes")
    b=sum(x and not y for x,y in zip(old,new));c=sum(y and not x for x,y in zip(old,new));n=b+c
    if n>10000:raise ValueError("teaching limit")
    if not n:return b,c,1.
    tail=sum(math.comb(n,i) for i in range(min(b,c)+1))
    return b,c,min(1.,(2*tail)/(2**n))
