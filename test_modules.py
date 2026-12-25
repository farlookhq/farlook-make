import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).parent


def read(name):
    return json.loads((ROOT / (name + ".json")).read_text())


class ModuleTests(unittest.TestCase):
    def test_connection(self):
        for section in ("base", "connection-communication"):
            block = read(section)
            self.assertIn("request.headers.authorization", block["log"]["sanitize"])
            self.assertIn("statusCode", block["response"]["error"]["message"])
            self.assertIn("apiKey", block["headers"]["Authorization"])
        self.assertEqual(read("connection-communication")["url"], "https://farlook.dev/v1/auth/status")
        self.assertIn("body.authenticated", read("connection-communication")["response"]["valid"])

    def test_modules(self):
        modules = read("modules")
        self.assertEqual(set(modules), {"search", "extract", "crawl", "job", "api-call"})
        for name in modules:
            with self.subTest(module=name):
                params = {p["name"] for p in read(name + "/parameters")}
                comm = read(name + "/communication")
                self.assertEqual(set(re.findall(r"parameters\.(\w+)", json.dumps(comm))), params)
                fields = {f["name"] for f in read(name + "/interface")}
                self.assertEqual(set(read(name + "/sample")), fields)
                output = comm["response"]["output"]
                if isinstance(output, dict):
                    self.assertEqual(set(output), fields)

    def test_limits(self):
        for name, maximum in [("search", 10), ("crawl", 20)]:
            limit = read(name + "/parameters")[1]
            self.assertEqual(limit["validate"], {"min": 1, "max": maximum})
        comm = read("search/communication")
        self.assertEqual(comm["response"]["limit"], comm["body"]["max_results"])
        self.assertEqual(comm["response"]["iterate"], "{{body.results}}")

    def test_universal(self):
        pattern = read("api-call/parameters")[0]["validate"]["pattern"]
        self.assertRegex("/v1/auth/status", pattern)
        for path in ("https://example.org/", "//example.org", "/v1/../other"):
            self.assertNotRegex(path, pattern)
        self.assertEqual(read("api-call/communication")["url"], "https://farlook.dev/{{parameters.url}}")
