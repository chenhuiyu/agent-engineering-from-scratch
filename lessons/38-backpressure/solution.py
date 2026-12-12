import asyncio
async def process(items,fn,workers=3,capacity=2):
    if workers<1 or capacity<1: raise ValueError('bounds')
    q=asyncio.Queue(capacity); out={}; sentinel=object()
    async def produce():
        for i,item in enumerate(items): await q.put((i,item))
        for _ in range(workers): await q.put(sentinel)
    async def work():
        while True:
            job=await q.get()
            if job is sentinel: return
            i,item=job; out[i]=await fn(item)
    tasks=[asyncio.create_task(produce()),*[asyncio.create_task(work()) for _ in range(workers)]]
    try: await asyncio.gather(*tasks)
    finally:
        for t in tasks:
            if not t.done(): t.cancel()
        await asyncio.gather(*tasks,return_exceptions=True)
    return [out[i] for i in sorted(out)]
