import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_stale_worker(self):
        lease, sink = Lease(), Sink()
        a = lease.acquire(0,5)
        self.assertIsNone(lease.acquire(4,5))
        b = lease.acquire(5,5)
        self.assertGreater(b,a)
        self.assertTrue(sink.write(b,"new"))
        self.assertFalse(sink.write(a,"old"))
        self.assertEqual(sink.value,"new")
        self.assertTrue(sink.write(b,"retry"))

    def test_invalid(self):
        lease=Lease()
        lease.acquire(10,1)
        with self.assertRaises(ValueError):
            lease.acquire(9,1)
        with self.assertRaises(ValueError):
            lease.acquire(12,0)
        self.assertFalse(Sink().write(0,"bad"))
