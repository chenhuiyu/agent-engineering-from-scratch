import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_contract(self):
        import asyncio
        async def scenario():
            active=peak=0
            async def fn(x):
                nonlocal active,peak
                active+=1; peak=max(peak,active)
                try:
                    await asyncio.sleep(.001)
                    return x*2
                finally: active-=1
            assert await process(range(10),fn,3,2)==list(range(0,20,2))
            assert 1<=peak<=3
            async def fail(x): raise RuntimeError('oops')
            with self.assertRaises(RuntimeError): await asyncio.wait_for(process(range(100),fail),1)
        asyncio.run(scenario())
