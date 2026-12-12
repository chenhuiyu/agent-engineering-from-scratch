def apply(lines,hunks):
    lines=list(lines);ordered=sorted(hunks,key=lambda h:h[0]);end=0
    for start,old,new in ordered:
        if type(start) is not int or start<end or not old or start+len(old)>len(lines) or lines[start:start+len(old)]!=list(old):
            raise ValueError("stale or overlapping hunk")
        end=start+len(old)
    result=lines[:]
    for start,old,new in reversed(ordered):result[start:start+len(old)]=new
    return result
