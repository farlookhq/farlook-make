import json
import unittest
from pathlib import Path


class RequestTest(unittest.TestCase):
    def test_body(self):
        data = json.loads(Path(__file__).with_name("request.json").read_text())
        self.assertTrue(data["url"].startswith("https://"))
        self.assertEqual(data["formats"], ["markdown"])
