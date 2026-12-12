import os
import unittest
if os.environ.get("AGENT_LAB_EXERCISE") == "1":
    from exercise import *
else:
    from solution import *

class LabTest(unittest.TestCase):
    def test_replay(self):
        events=[{"seq":1,"kind":"started"},{"seq":2,"kind":"tool_result","value":"order found"},{"seq":3,"kind":"finished"}]
        expected={"status":"finished","results":["order found"]}
        self.assertEqual(replay(events),expected)
        self.assertEqual(replay(events),expected)
        self.assertEqual(replay([]),{"status":"new","results":[]})

    def test_invalid(self):
        for events in ([{"seq":2,"kind":"started"}],[{"seq":1,"kind":"finished"}],[{"seq":1,"kind":"started"},{"seq":1,"kind":"started"}],[{"seq":1,"kind":"started"},{"seq":2,"kind":"finished"},{"seq":3,"kind":"tool_result","value":1}]):
            with self.subTest(events=events), self.assertRaises(ValueError):
                replay(events)
