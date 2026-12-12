def dpo_loss(chosen,rejected,ref_chosen,ref_rejected,beta):
    import math
    if not all(math.isfinite(x) for x in (chosen,rejected,ref_chosen,ref_rejected,beta)) or beta<=0:
        raise ValueError("invalid parameters")
    x=-beta*((chosen-rejected)-(ref_chosen-ref_rejected))
    return max(x,0)+math.log1p(math.exp(-abs(x)))
