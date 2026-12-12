def nll(logits,labels,mask):
    import math
    if not len(logits)==len(labels)==len(mask):raise ValueError("length mismatch")
    out=[]
    for row,y,keep in zip(logits,labels,mask):
        if not keep:continue
        if not row or type(y) is not int or not 0<=y<len(row) or not all(math.isfinite(x) for x in row):
            raise ValueError("invalid active row")
        m=max(row)
        out.append(math.log(sum(math.exp(x-m) for x in row))+(m-row[y]))
    if not out:raise ValueError("empty supervision")
    return sum(out)/len(out)
