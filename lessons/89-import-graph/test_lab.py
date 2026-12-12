import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_imports(self):
        self.assertEqual(imports("import a.b, c\nfrom .utils import f\nfrom .. import x"),{"a.b","c",".utils",".."})
        self.assertEqual(imports("x='import nope'"),set())
    def test_bad(self):
        with self.assertRaises(SyntaxError):imports("from import")
