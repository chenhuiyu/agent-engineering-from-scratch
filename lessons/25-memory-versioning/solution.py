def update(store,user,key,expected,value,source):
    if not user or not key or not source: raise ValueError('provenance')
    current=store.get((user,key),{'version':0})['version']
    if expected!=current: raise ValueError('conflict')
    store[(user,key)]={'version':current+1,'value':value,'source':source}
    return current+1
