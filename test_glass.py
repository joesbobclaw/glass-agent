import unittest
from unittest.mock import patch
from glass import gate, run

class GlassTests(unittest.TestCase):
    def test_feedback(self):
        r = run("fixture")
        self.assertEqual(r["stop"], "final_reply")
        self.assertEqual(len(r["steps"]), 3)
        self.assertEqual(r["steps"][1]["request"]["messages"][-1]["role"], "tool")
        self.assertEqual(len(r["steps"][0]["request"]["messages"]), 2)

    def test_denial(self):
        r = run("denied-fixture")
        self.assertEqual(r["stop"], "denied")
        self.assertEqual(r["steps"][0]["decisions"][0]["status"], "denied")
        self.assertNotIn("result", r["steps"][0]["decisions"][0])

    def test_argument_validation(self):
        for args in (None, [], {}, {"id": []}, {"id": "../secret"}, {"id": "viewer", "extra": 1}):
            self.assertEqual(gate("inspect_change", args)["status"], "denied")

    def test_halt(self):
        with patch("pathlib.Path.exists", return_value=True), patch("glass.live") as live:
            self.assertEqual(run("live")["stop"], "halted")
            live.assert_not_called()
