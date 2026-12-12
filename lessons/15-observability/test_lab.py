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
        assert m.summarize([{"duration_ms":i,"ok":i!=5} for i in range(1,21)]) == {"count":20,"errors":1,"p95_ms":19}
        assert m.summarize([])["p95_ms"] is None
        with self.assertRaises(ValueError): m.summarize([{"duration_ms":-1,"ok":True}])

if __name__ == "__main__":
    unittest.main()
