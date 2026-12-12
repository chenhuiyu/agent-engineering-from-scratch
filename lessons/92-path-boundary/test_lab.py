import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_containment(self):
        from pathlib import Path
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            base=Path(td)/"repo";base.mkdir()
            self.assertEqual(resolve_inside(base,"src/a.py"),base/"src/a.py")
            with self.assertRaises(PermissionError):resolve_inside(base,"../other")
            (base/"link").symlink_to(Path(td),target_is_directory=True)
            with self.assertRaises(PermissionError):resolve_inside(base,"link/outside")
    def test_absolute(self):
        from pathlib import Path
        with self.assertRaises(PermissionError):resolve_inside(Path.cwd(),"/")
