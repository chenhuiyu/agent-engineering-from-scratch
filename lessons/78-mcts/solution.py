def mcts(tree,rewards,root,steps,seed):
    import math,random
    from collections import defaultdict
    if type(steps) is not int or steps<1 or not tree.get(root):raise ValueError("invalid budget/root")
    rng=random.Random(seed);n=defaultdict(int);total=defaultdict(float)
    for _ in range(steps):
        path=[root];u=root
        while tree.get(u):
            children=tree[u];unseen=[v for v in children if n[tuple(path+[v])]==0]
            if unseen:
                u=rng.choice(unseen);path.append(u)
                leaf=u;seen=set(path)
                while tree.get(leaf):
                    leaf=rng.choice(tree[leaf])
                    if leaf in seen:raise ValueError("cycle")
                    seen.add(leaf)
                reward=rewards[leaf];break
            u=max(children,key=lambda v:total[tuple(path+[v])]/n[tuple(path+[v])]+math.sqrt(2*math.log(n[tuple(path)])/n[tuple(path+[v])]))
            if u in path:raise ValueError("cycle")
            path.append(u)
        else:reward=rewards[u]
        if not 0<=reward<=1:raise ValueError("invalid reward")
        for i in range(1,len(path)+1):
            key=tuple(path[:i]);n[key]+=1;total[key]+=reward
    return max(tree[root],key=lambda v:(n[(root,v)],total[(root,v)]))
