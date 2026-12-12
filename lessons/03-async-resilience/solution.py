import asyncio

async def fetch_all(items, fetch, limit=3, timeout=1):
    if limit < 1 or timeout <= 0:
        raise ValueError("invalid limits")
    sem = asyncio.Semaphore(limit)
    async def one(item):
        async with sem:
            return await asyncio.wait_for(fetch(item), timeout)
    tasks = [asyncio.create_task(one(item)) for item in items]
    try:
        return await asyncio.gather(*tasks)
    finally:
        for task in tasks:
            if not task.done(): task.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)
