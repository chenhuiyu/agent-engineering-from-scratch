def window(text,start,end,max_lines):
    if any(type(v) is not int for v in (start,end,max_lines)) or start<1 or end<start or max_lines<1:
        raise ValueError("invalid range")
    lines=text.splitlines()
    stop=min(end,len(lines))
    cap=min(stop,start+max_lines-1)
    return [(i,lines[i-1]) for i in range(start,cap+1)],cap<stop
