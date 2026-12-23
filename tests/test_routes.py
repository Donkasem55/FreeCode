import http.client
import threading
import unittest
from wsgiref.simple_server import make_server

from main import server


class RouteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.httpd = make_server("127.0.0.1", 0, server)
        cls.worker = threading.Thread(target=cls.httpd.serve_forever, daemon=True)
        cls.worker.start()

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()
        cls.worker.join(timeout=5)
        cls.httpd.server_close()

    def request(self, path, method="GET"):
        connection = http.client.HTTPConnection(
            "127.0.0.1", self.httpd.server_port, timeout=3
        )
        try:
            connection.request(method, path)
            response = connection.getresponse()
            return response.status, dict(response.getheaders()), response.read()
        finally:
            connection.close()

    def test_home_and_legacy_home(self):
        for path in ("/", "/index.html"):
            with self.subTest(path=path):
                status, headers, body = self.request(path)
                self.assertEqual(status, 200)
                self.assertIn(b"Hello FreeCode!", body)
                self.assertIn(b'href="/" class="active"', body)
                self.assertIn(b"<title>FreeCode | Home</title>", body)

    def test_python_course_and_navigation(self):
        for path in ("/course", "/course/python", "/course/python/"):
            with self.subTest(path=path):
                status, headers, body = self.request(path)
                self.assertEqual(status, 200)
                self.assertIn(b"<title>FreeCode | Python</title>", body)
                self.assertIn(b'if x &lt; 3:\n    print("Hello!")', body)
                self.assertIn(b'href="/course/python" class="active"', body)
                self.assertIn(b"Reveal answer", body)

    def test_stylesheet_and_legacy_path(self):
        for path in ("/index.css", "/xml/index.css"):
            with self.subTest(path=path):
                status, headers, body = self.request(path)
                self.assertEqual(status, 200)
                self.assertTrue(headers["Content-Type"].startswith("text/css"))
                self.assertIn(b".heading", body)

    def test_svg_assets(self):
        for path in ("/logo.svg", "/bg.svg"):
            with self.subTest(path=path):
                status, headers, body = self.request(path)
                self.assertEqual(status, 200)
                self.assertEqual(headers["Content-Type"], "image/svg+xml")
                self.assertIn(b"<svg", body)

    def test_unknown_routes_and_files(self):
        for path in (
            "/missing", "/missing.css", "/missing.svg", "/favicon.ico",
            "/course/unknown", "/other/index.css", "/main.py",
            "/xml/../main.py", "/course/%3Cb%3E",
        ):
            with self.subTest(path=path):
                status, headers, body = self.request(path)
                self.assertEqual(status, 404)
                self.assertNotIn(b"<b>", body)

    def test_unsupported_method(self):
        status, headers, body = self.request("/", "POST")
        self.assertEqual(status, 405)
        self.assertEqual(headers["Allow"], "GET, HEAD")

    def test_head_has_no_body(self):
        status, headers, body = self.request("/", "HEAD")
        get_status, get_headers, get_body = self.request("/")
        self.assertEqual(status, 200)
        self.assertEqual(body, b"")
        self.assertEqual(headers["Content-Length"], str(len(get_body)))


if __name__ == "__main__":
    unittest.main()
