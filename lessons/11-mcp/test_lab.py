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
        assert m.request(1,"tools/list") == {"jsonrpc":"2.0","id":1,"method":"tools/list"}
        assert m.result({"jsonrpc":"2.0","id":1,"result":{"tools":[]}},1) == {"tools":[]}
        with self.assertRaises(ValueError): m.result({"jsonrpc":"2.0","id":2,"result":{}},1)
        with self.assertRaises(ValueError): m.result({"jsonrpc":"2.0","id":1,"error":{}},1)

if __name__ == "__main__":
    unittest.main()
