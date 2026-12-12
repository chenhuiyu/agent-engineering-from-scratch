def split(rows, seed, test_fraction):
    import hashlib, json, math
    if not isinstance(seed,str) or not math.isfinite(test_fraction) or not 0 < test_fraction < 1:
        raise ValueError("invalid split parameters")
    train,test=[],[]
    for row in rows:
        group,_ = row
        if not isinstance(group,str) or not group:
            raise ValueError("invalid group")
        key=json.dumps([seed,group],ensure_ascii=False,separators=(",",":")).encode()
        bucket=int.from_bytes(hashlib.sha256(key).digest()[:8],"big")/2**64
        (test if bucket < test_fraction else train).append(row)
    return train,test
