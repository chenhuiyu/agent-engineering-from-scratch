import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_contract(self):
        raw='{"delta":"你好"}\n{"done":true}\n'.encode()
        assert assemble([raw[:12],raw[12:]])=='你好'
        with self.assertRaises(ValueError): assemble([b'{"delta":"a"}\n'])
        with self.assertRaises(ValueError): assemble([raw],3)
        with self.assertRaises(ValueError): assemble([raw,b'{"delta":"x"}\n'])
