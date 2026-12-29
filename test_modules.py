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
        self.assertEqual(
            read("connection-communication")["url"],
            "https://farlook.dev/v1/auth/status",
        )
        self.assertIn(
            "body.authenticated", read("connection-communication")["response"]["valid"]
        )

    def test_modules(self):
        modules = read("modules")
        self.assertEqual(len(modules), 28)
        for name in modules:
            with self.subTest(module=name):
                def names(fields):
                    for field in fields:
                        yield field["name"]
                        options = field.get("options")
                        if isinstance(options, dict):
                            yield from names(options.get("nested", []))

                params = set(names(read(name + "/parameters")))
                comm = read(name + "/communication")
                self.assertEqual(
                    set(re.findall(r"parameters\.(\w+)", json.dumps(comm))), params
                )
                fields = {f["name"] for f in read(name + "/interface")}
                self.assertEqual(set(read(name + "/sample")), fields)
                output = comm["response"]["output"]
                if isinstance(output, dict):
                    if "{{...}}" in output:
                        self.assertEqual(output["{{...}}"], "{{item}}")
                        self.assertEqual(
                            set(output) - {"{{...}}"},
                            {"request_id", "representations", "usage"},
                        )
                    else:
                        self.assertEqual(set(output), fields)

    def test_catalog_options(self):
        platform = read("data-call/parameters")[0]
        self.assertEqual(platform["options"]["store"], "rpc://dataPlatforms")
        self.assertEqual(platform["options"]["nested"][0]["options"], "rpc://dataMethods")
        self.assertEqual(read("rpc/dataMethods")["qs"]["platform"], "{{parameters.platform}}")
        for kind in ["Categories", "Platforms", "Methods"]:
            rpc = read("rpc/data" + kind)
            self.assertEqual(rpc["method"], "GET")
            self.assertEqual(rpc["url"], "/data/" + kind.lower())
            self.assertIn("next_cursor", rpc["pagination"]["qs"]["cursor"])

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
        self.assertEqual(
            read("api-call/communication")["url"],
            "https://farlook.dev/{{substring(parameters.url, 1)}}",
        )

    def test_routes(self):
        expected = {
            "data-categories": ("GET", "/data/categories"),
            "data-platforms": ("GET", "/data/platforms"),
            "data-methods": ("GET", "/data/methods"),
            "data-platform": ("GET", "/data/platforms/{id}"),
            "data-method": ("GET", "/data/methods/{id}/{id}"),
            "data-call": ("POST", "/data/{id}/{id}"),
            "search": ("POST", "/search"),
            "extract": ("POST", "/extract"),
            "map": ("POST", "/map"),
            "crawl": ("POST", "/crawl"),
            "research": ("POST", "/research"),
            "batch-extract": ("POST", "/batch-extract"),
            "jobs": ("GET", "/jobs"),
            "job": ("GET", "/jobs/{id}"),
            "cancel-job": ("POST", "/jobs/{id}/cancel"),
            "register-webhook": ("POST", "/jobs/{id}/webhook"),
            "webhook-status": ("GET", "/jobs/{id}/webhook"),
            "auth-status": ("GET", "/auth/status"),
            "usage": ("GET", "/usage"),
            "logs": ("GET", "/logs"),
            "create-monitor": ("POST", "/monitors"),
            "monitors": ("GET", "/monitors"),
            "get-monitor": ("GET", "/monitors/{id}"),
            "stop-monitor": ("DELETE", "/monitors/{id}"),
            "monitor-history": ("GET", "/monitors/{id}/history"),
            "contents": ("POST", "/contents"),
            "rewind": ("POST", "/rewind"),
        }
        for slug, (method, path) in expected.items():
            comm = read(slug + "/communication")
            self.assertEqual(comm["method"], method)
            self.assertEqual(
                re.sub(r"\{\{encodeURL\(parameters\.\w+\)\}\}", "{id}", comm["url"]),
                path,
            )
            if slug in (
                "register-webhook",
                "create-monitor",
                "stop-monitor",
                "cancel-job",
            ):
                self.assertIn("connection.allowWrites === true", comm["condition"])
                self.assertIn("parameters.confirm === true", comm["condition"])
        self.assertEqual(len(expected), 27)

    def test_secrets(self):
        for slug in ("register-webhook", "create-monitor"):
            self.assertNotIn("secret", json.dumps(read(slug + "/parameters")).lower())
        self.assertIn("request.body.secret", read("base")["log"]["sanitize"])
        self.assertIn("request.body.alerts", read("base")["log"]["sanitize"])
