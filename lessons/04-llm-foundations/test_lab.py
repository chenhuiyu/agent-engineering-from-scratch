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
        assert m.parse_triage('{"intent":"billing","confidence":0.9}')["intent"] == "billing"
        for v in ['true','NaN','2','"0.8"']:
            with self.assertRaises(ValueError): m.parse_triage('{"intent":"billing","confidence":'+v+'}')

if __name__ == "__main__":
    unittest.main()
