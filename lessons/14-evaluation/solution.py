def evaluate(predict,cases):
    total = correct = 0
    by_label = {}
    for x,y in cases:
        total += 1
        stat = by_label.setdefault(y,{"total":0,"correct":0}); stat["total"] += 1
        try: ok = predict(x) == y
        except Exception: ok = False
        if ok: correct += 1; stat["correct"] += 1
    return {"total":total,"correct":correct,"accuracy":correct/total if total else None,"by_label":by_label}
