import math
def gate(n,quality,baseline,p95,violations,min_n=100):
    if n<0 or min_n<1 or violations<0 or not all(map(math.isfinite,[quality,baseline,p95])) or not (0<=quality<=1 and 0<=baseline<=1) or p95<0: raise ValueError('metrics')
    if violations or quality+0.02<baseline-1e-12 or p95>2000: return 'rollback'
    return 'hold' if n<min_n else 'promote'
