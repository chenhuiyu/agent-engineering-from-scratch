def memory(lengths,layers,kv_heads,head_dim,element_bytes,block):
    args=(layers,kv_heads,head_dim,element_bytes,block)
    if any(type(x) is not int or x<=0 for x in args):
        raise ValueError("invalid model geometry")
    lengths=list(lengths)
    if any(type(x) is not int or x<0 for x in lengths):
        raise ValueError("invalid length")
    per=2*layers*kv_heads*head_dim*element_bytes
    return sum(lengths)*per,sum((t+block-1)//block*block for t in lengths)*per
