import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_contract(self):
        b=Bucket(3,2)
        assert b.take(3,0) and not b.take(1,0)
        assert b.take(1,.5) and not b.take(1,.5)
        assert b.take(3,100)
        with self.assertRaises(ValueError): b.take(1,99)
