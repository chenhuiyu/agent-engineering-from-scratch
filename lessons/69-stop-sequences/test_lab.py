import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_cross_chunk(self):
        self.assertEqual(collect([[1,2],[3,4]],[2,3]),([1],True))
        self.assertEqual(collect([[1,2],[4]],[2,3]),([1,2,4],False))
        self.assertEqual(collect([[2,2,3]],[2,3]),([2],True))
    def test_no_read_after(self):
        def chunks():
            yield [1]
            raise AssertionError("read after stop")
        self.assertEqual(collect(chunks(),[1]),([],True))
