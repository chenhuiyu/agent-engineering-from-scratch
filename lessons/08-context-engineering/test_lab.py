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
        assert m.pack(["sys"],[(1,"aa"),(3,"longgg"),(2,"bb")],7,len) == ["sys","bb","aa"]
        with self.assertRaises(ValueError): m.pack(["system"],[],2,len)
        assert m.pack([],[(1,"a"),(1,"b")],1,len) == ["a"]

if __name__ == "__main__":
    unittest.main()
