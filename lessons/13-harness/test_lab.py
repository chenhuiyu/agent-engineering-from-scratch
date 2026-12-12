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
        import sqlite3
        with sqlite3.connect(":memory:") as db:
            assert m.apply(db,"a",3) == 3
            assert m.apply(db,"a",3) == 3
            assert m.apply(db,"b",2) == 5
            with self.assertRaises(ValueError): m.apply(db,"a",9)
            assert m.apply(db,"b",2) == 5
        db.close()

if __name__ == "__main__":
    unittest.main()
