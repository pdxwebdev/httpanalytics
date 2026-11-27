import unittest
from types import SimpleNamespace

from plugins.httpanalytics.capture import browser_name, build_record, clean_referer, skip_path


class Handler:
    def __init__(self, path, method="GET", ua="Mozilla/5.0 Chrome/120", query=""):
        self.request = SimpleNamespace(
            path=path,
            method=method,
            remote_ip="203.0.113.10",
            host="node.example",
            headers={
                "User-Agent": ua,
                "Referer": "https://example.com/from?token=secret",
            },
            uri=path + query,
        )
        self._headers = {"Content-Length": "12"}
        self._analytics_t0 = None
        self._cookie = "a" * 32

    def get_cookie(self, name):
        return self._cookie

    def get_status(self):
        return 200


class TestHttpAnalytics(unittest.TestCase):
    def test_skips_dashboard_api(self):
        self.assertTrue(skip_path("/analytics/api/overview"))
        self.assertIsNone(build_record(Handler("/analytics/api/overview")))

    def test_strips_query_and_referer_secrets(self):
        doc = build_record(Handler("/pool", query="?code=secret"))
        self.assertEqual(doc["path"], "/pool")
        self.assertNotIn("secret", str(doc))
        self.assertEqual(clean_referer("https://example.com/from?token=secret"), "https://example.com/from")
        self.assertEqual(doc["referer"], "https://example.com/from")
        self.assertEqual(doc["browser"], "Chrome")
        self.assertFalse(doc["bot"])

    def test_browser_and_bot(self):
        self.assertEqual(browser_name("curl/8.0"), "curl")
        self.assertTrue(build_record(Handler("/x", ua="curl/8.0"))["bot"])


if __name__ == "__main__":
    unittest.main()
