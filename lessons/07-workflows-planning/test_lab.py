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
        assert m.order_tasks({"answer":["policy"],"policy":["order"],"order":[]}) == ["order","policy","answer"]
        assert m.order_tasks({"b":[],"a":[]}) == ["a","b"]
        for g in [{"a":["b"]},{"a":["b"],"b":["a"]}]:
            with self.assertRaises(ValueError): m.order_tasks(g)

if __name__ == "__main__":
    unittest.main()
