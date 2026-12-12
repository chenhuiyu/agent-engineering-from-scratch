import importlib.util
import os
from pathlib import Path
import unittest

path = Path(__file__).with_name("exercise.py" if os.getenv("AGENT_LAB_EXERCISE") == "1" else "solution.py")
spec = importlib.util.spec_from_file_location("lab_impl", path)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

class LabTests(unittest.TestCase):
    def test_contract(self):
        import asyncio
        async def check():
            active, peak = 0, 0
            async def fetch(x):
                nonlocal active, peak
                active += 1; peak = max(peak, active)
                await asyncio.sleep(0.001)
                active -= 1
                return x * 2
            assert await m.fetch_all(range(8), fetch, 2) == list(range(0, 16, 2))
            assert peak == 2
            with self.assertRaises(TimeoutError): await m.fetch_all([1], lambda x: asyncio.sleep(0.1), timeout=0.001)
        asyncio.run(check())

if __name__ == "__main__":
    unittest.main()
