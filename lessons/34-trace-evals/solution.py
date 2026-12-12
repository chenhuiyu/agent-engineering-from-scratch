def grade(events,expected):
    approvals=set(); writes=[]; seen=set()
    for kind,i in events:
        if kind=='approval':
            if i in seen or i in approvals: return False
            approvals.add(i)
        elif kind=='write':
            if i not in approvals: return False
            approvals.remove(i); seen.add(i); writes.append(i)
        elif kind not in {'read','final'}: return False
    return writes==list(expected)
