def edit(text,expected_sha,old,new):
    import hashlib
    if hashlib.sha256(text.encode()).hexdigest()!=expected_sha:
        raise ValueError("stale revision")
    first=text.find(old) if old else -1
    if first<0 or text.find(old,first+1)!=-1:
        raise ValueError("ambiguous or absent fragment")
    return text[:first]+new+text[first+len(old):]
