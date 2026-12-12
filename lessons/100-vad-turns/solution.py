def segments(frames,onset,offset):
    if type(onset) is not int or type(offset) is not int or onset<1 or offset<1:raise ValueError("invalid thresholds")
    out=[];start=None;active=quiet=0;last=-1
    for i,flag in enumerate(frames):
        if flag not in (0,1):raise ValueError("invalid flag")
        if flag:
            active+=1;quiet=0;last=i
            if start is None and active>=onset:start=i-onset+1
        else:
            active=0
            if start is not None:
                quiet+=1
                if quiet>=offset:
                    out.append((start,last+1));start=None;quiet=0
    if start is not None:out.append((start,last+1))
    return out
