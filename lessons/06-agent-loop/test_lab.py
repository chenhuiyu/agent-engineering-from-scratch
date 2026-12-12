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
        def model(events):
            return {"final":str(events[-1]["result"])} if events else {"tool":"stock","args":{"sku":"A"}}
        assert m.run(model, lambda n,a: 3)[0] == "3"
        with self.assertRaises(RuntimeError): m.run(lambda e:{"tool":"x","args":{}}, lambda n,a:0, 2)
        with self.assertRaises(RuntimeError): m.run(lambda e:{"text":"done"}, lambda n,a:0)

if __name__ == "__main__":
    unittest.main()
