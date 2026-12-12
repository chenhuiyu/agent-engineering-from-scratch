def collect(chunks,stop):
    stop=list(stop)
    if not stop:raise ValueError("empty stop")
    buf=[];out=[]
    for chunk in chunks:
        for t in chunk:
            buf.append(t)
            if buf==stop:return out,True
            while buf and buf!=stop[:len(buf)]:
                out.append(buf.pop(0))
    return out+buf,False
