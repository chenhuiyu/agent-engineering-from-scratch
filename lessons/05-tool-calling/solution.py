def dispatch(name, args, catalog):
    if name != "lookup_stock": return {"ok": False, "error": "unknown_tool"}
    if not isinstance(args, dict) or set(args) != {"sku"} or not isinstance(args["sku"], str) or not args["sku"]:
        return {"ok": False, "error": "invalid_args"}
    if args["sku"] not in catalog: return {"ok": False, "error": "not_found"}
    return {"ok": True, "stock": catalog[args["sku"]]}
