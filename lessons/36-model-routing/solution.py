def frontier(options):
    def dominates(a,b):
        return a['quality']>=b['quality'] and a['cost']<=b['cost'] and a['latency']<=b['latency'] and (a['quality']>b['quality'] or a['cost']<b['cost'] or a['latency']<b['latency'])
    return sorted(a['id'] for a in options if not any(dominates(b,a) for b in options))
