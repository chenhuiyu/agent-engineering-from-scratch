import unittest
from agent import Runtime, simulated_model

class TestAgent(unittest.TestCase):
    def test_own_order(self):
        self.assertEqual(Runtime().run("alice","Where is A100?",simulated_model).answer,"Your order is shipped.")
    def test_tenant_isolation(self):
        out=Runtime().run("alice","Where is B200?",simulated_model)
        self.assertEqual(out.answer,"I could not find an order available to you.")
        self.assertFalse(out.trace[1]["ok"])
    def test_missing_order(self):
        self.assertEqual(Runtime().run("bob","Where is my order?",simulated_model).answer,"Please provide your order ID.")
    def test_unknown_tool(self):
        def decide(q,h):
            if h: return {"final":h[-1]["result"]["error"]}
            return {"tool":"delete_order","args":{"order_id":"A100"}}
        self.assertEqual(Runtime().run("alice","delete",decide).answer,"tool_not_allowed")
    def test_loop_budget(self):
        out=Runtime(max_steps=2).run("alice","test",lambda q,h:{"tool":"lookup_order","args":{"order_id":"A100"}})
        self.assertIn("step limit",out.answer)
        self.assertEqual(len(out.trace),4)
    def test_invalid_action(self):
        self.assertIn("Unable",Runtime().run("alice","test",lambda q,h:None).answer)
