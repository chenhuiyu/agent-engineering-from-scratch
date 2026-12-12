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
        assert m.search([1,0],{"b":[1,1],"c":[0,1],"a":[2,0]},2) == ["a","b"]
        assert m.search([1],{"b":[1],"a":[2]},2) == ["a","b"]
        with self.assertRaises(ValueError): m.search([0],{},1)
        with self.assertRaises(ValueError): m.search([1],{"a":[1,2]},1)

if __name__ == "__main__":
    unittest.main()
