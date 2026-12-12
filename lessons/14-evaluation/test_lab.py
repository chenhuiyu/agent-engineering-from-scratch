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
        r = m.evaluate(lambda x:"a",[(1,"a"),(2,"b")]); assert r["accuracy"] == .5 and r["by_label"]["b"]["correct"] == 0
        assert m.evaluate(lambda x:x,[])["accuracy"] is None
        assert m.evaluate(lambda x:1/0,[(1,"a")])["correct"] == 0

if __name__ == "__main__":
    unittest.main()
