def allowed(actor,action,args,approval=None):
    if not isinstance(actor,str) or not actor or not isinstance(args,dict) or args.get("owner") != actor: return False
    if action == "read_order": return set(args)=={"owner","order_id"} and isinstance(args["order_id"],str) and bool(args["order_id"])
    if action != "change_address" or set(args)!={"owner","order_id","address"} or not all(isinstance(args[k],str) and args[k] for k in args): return False
    return approval == {"actor":actor,"action":action,"args":args}
