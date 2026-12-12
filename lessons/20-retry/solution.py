import math
def delay(attempt,remaining,random01,base=.5,cap=8):
    if type(attempt) is not int or attempt<0 or not all(map(math.isfinite,[remaining,random01,base,cap])) or not 0<=random01<=1 or base<=0 or cap<=0: raise ValueError('policy')
    upper=cap if attempt>=max(0, math.log2(cap)-math.log2(base)) else min(cap,math.ldexp(base,attempt))
    wait=upper*random01
    return wait if remaining>wait else None
