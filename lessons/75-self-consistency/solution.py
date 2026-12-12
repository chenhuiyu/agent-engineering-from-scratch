def vote(answers):
    from collections import Counter
    answers=list(answers)
    if not answers:raise ValueError("no samples")
    counts=Counter()
    abstain=0
    for a in answers:
        if a is None or isinstance(a,str) and not a.strip():abstain+=1
        elif isinstance(a,str):counts[a.strip().casefold()]+=1
        else:raise ValueError("invalid answer")
    if not counts:return None,0.,abstain
    winner=min(counts,key=lambda a:(-counts[a],a))
    return winner,counts[winner]/len(answers),abstain
