def allowed_next(sequences,prefix,eos=-1):
    prefix=tuple(prefix)
    if eos in prefix:raise ValueError("prefix includes EOS")
    out=set()
    for seq in sequences:
        seq=tuple(seq)
        if eos in seq:raise ValueError("sequence includes EOS")
        if seq[:len(prefix)]==prefix:
            out.add(seq[len(prefix)] if len(seq)>len(prefix) else eos)
    return out
