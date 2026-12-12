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
        assert m.dispatch("lookup_stock", {"sku":"A"}, {"A":0}) == {"ok":True,"stock":0}
        assert m.dispatch("delete", {}, {})["error"] == "unknown_tool"
        assert m.dispatch("lookup_stock", {"sku":1}, {})["error"] == "invalid_args"
        assert m.dispatch("lookup_stock", {"sku":"X"}, {})["error"] == "not_found"

if __name__ == "__main__":
    unittest.main()
