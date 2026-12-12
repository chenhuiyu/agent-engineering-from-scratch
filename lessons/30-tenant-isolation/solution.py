def retrieve(actor,documents,k):
    if not isinstance(actor,str) or not actor or k<0: raise ValueError('request')
    allowed=[d for d in documents if d.get('owner')==actor or d.get('public') is True]
    return [d['id'] for d in sorted(allowed,key=lambda d:(-d['score'],d['id']))[:k]]
