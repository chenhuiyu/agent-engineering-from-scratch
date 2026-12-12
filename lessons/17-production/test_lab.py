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
        now=[0]; b=m.Breaker(clock=lambda:now[0]); calls=[]
        def fail(): calls.append(1); raise ValueError("down")
        for _ in range(2):
            with self.assertRaises(ValueError): b.call(fail)
        with self.assertRaises(RuntimeError): b.call(fail)
        assert len(calls)==2
        now[0]=10; assert b.call(lambda:"ok")=="ok"

if __name__ == "__main__":
    unittest.main()
