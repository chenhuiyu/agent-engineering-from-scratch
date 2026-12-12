import math
def accept(record,actor,action,args,now,used):
    if not isinstance(record,dict) or not actor or not action or not isinstance(args,dict): return False
    nonce=record.get('nonce'); expires=record.get('expires')
    if not isinstance(nonce,str) or not nonce or nonce in used or not isinstance(expires,(int,float)) or not math.isfinite(expires) or not math.isfinite(now) or now>=expires: return False
    if (record.get('actor'),record.get('action'),record.get('args'))!=(actor,action,args): return False
    used.add(nonce); return True
