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
        pages = {None: ([1], "a"), "a": ([], "b"), "b": ([2], None)}
        assert m.collect(pages.__getitem__) == [1, 2]
        with self.assertRaises(RuntimeError): m.collect(lambda c: ([], "a"))
        with self.assertRaises(RuntimeError): m.collect(pages.__getitem__, 1)

if __name__ == "__main__":
    unittest.main()
