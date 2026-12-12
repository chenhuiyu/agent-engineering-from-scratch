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
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as tmp:
            p = str(Path(tmp)/"memory.db")
            mem = m.Memory(p); mem.put("u1","color","blue"); mem.put("u2","color","red"); mem.put("u1","color","purple"); mem.close()
            mem = m.Memory(p); assert mem.get("u1","color") == "purple"; assert mem.get("u2","color") == "red"
            mem.delete("u1","color"); assert mem.get("u1","color") is None; assert mem.get("u2","color") == "red"; mem.close()

if __name__ == "__main__":
    unittest.main()
