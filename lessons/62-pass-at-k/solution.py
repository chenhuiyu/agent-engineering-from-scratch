def pass_at_k(n,c,k):
    if any(type(x) is not int for x in (n,c,k)) or not 0<=c<=n or not 1<=k<=n:
        raise ValueError("invalid sample counts")
    if n-c<k:return 1.
    import math
    # log1p retains accuracy when c is small compared to n
    return -math.expm1(sum(math.log1p(-c/(n-i)) for i in range(k)))
