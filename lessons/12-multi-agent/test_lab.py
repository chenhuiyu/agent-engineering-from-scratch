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
        assert m.handoff("router",{"router":lambda:{"next":"billing"},"billing":lambda:{"answer":"ok"}}) == "ok"
        with self.assertRaises(RuntimeError): m.handoff("a",{"a":lambda:{"next":"a"}})
        with self.assertRaises(RuntimeError): m.handoff("a",{})

if __name__ == "__main__":
    unittest.main()
