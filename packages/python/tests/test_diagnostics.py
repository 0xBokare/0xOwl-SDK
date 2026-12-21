import unittest
from bowl_sdk.diagnostics import summarize_report


class Diagnostics(unittest.TestCase):
    def test_summary(self):
        result = summarize_report(
            {
                "format": "bowl-diagnostics",
                "version": 1,
                "sections": {
                    "network": {"requests": 0, "secret": "sentinel"},
                    "timeline": {"events": ["sentinel"]},
                },
            }
        )
        self.assertEqual(result["requests"], 0)
        self.assertEqual(result["events"], 1)
        self.assertIsNone(result["samples"])
        self.assertNotIn("sentinel", str(result))

    def test_invalid(self):
        for section in [
            None,
            [],
            {"network": {"requests": True}},
            {"network": {"failures": -1}},
            {"performance": {"samples": [0] * 61}},
            {"timeline": {"events": [0] * 201}},
        ]:
            with self.assertRaises(ValueError):
                summarize_report({"format": "bowl-diagnostics", "version": 1, "sections": section})
        with self.assertRaises(ValueError):
            summarize_report({"format": "bowl-diagnostics", "version": 2, "sections": {}})
