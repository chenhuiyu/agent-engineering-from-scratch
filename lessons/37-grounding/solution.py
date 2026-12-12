def verify(claims,evidence):
    return bool(claims) and all(i in evidence and isinstance(q,str) and bool(q.strip()) and q in evidence[i] for i,q in claims)
