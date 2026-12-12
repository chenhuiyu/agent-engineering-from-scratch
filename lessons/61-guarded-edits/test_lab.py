import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_edit(self):
        import hashlib
        sha=lambda s:hashlib.sha256(s.encode()).hexdigest()
        self.assertEqual(edit("x=1",sha("x=1"),"1","2"),"x=2")
        for text,h,old in [("x=2",sha("x=1"),"2"),("aaa",sha("aaa"),"aa"),("a",sha("a"),"")]:
            with self.assertRaises(ValueError):
                edit(text,h,old,"z")
