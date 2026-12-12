import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_nested(self):
        s="class A:\n    async def run(self):\n        def helper():\n            pass\n"
        self.assertEqual(symbols(s),[("A",1,4),("A.run",2,4),("A.run.helper",3,4)])
    def test_no_execution(self):
        self.assertEqual(symbols("raise RuntimeError('never execute')"),[])
        with self.assertRaises(SyntaxError):
            symbols("def (")
