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
        a={"owner":"u","order_id":"1","address":"new"}
        assert m.allowed("u","read_order",{"owner":"u","order_id":"1"})
        assert not m.allowed("v","read_order",{"owner":"u","order_id":"1"})
        assert not m.allowed("u","change_address",a)
        assert m.allowed("u","change_address",a,{"actor":"u","action":"change_address","args":dict(a)})
        assert not m.allowed("u","delete",a,{"actor":"u","action":"delete","args":a})

if __name__ == "__main__":
    unittest.main()
