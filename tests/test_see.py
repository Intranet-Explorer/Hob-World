import threading
import unittest
from http.server import ThreadingHTTPServer
from urllib.error import HTTPError
from urllib.request import urlopen

from hob.see import Page


class Art(unittest.TestCase):
    """The pixel-art view's routes: its page, its script, its pictures, and nothing outside hob/art/."""

    def test_routes(self):
        srv = ThreadingHTTPServer(("127.0.0.1", 0), Page)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        base = f"http://127.0.0.1:{srv.server_address[1]}"
        try:
            for path, kind in [("/art", "text/html"), ("/hobsprite.js", "text/javascript"), ("/art/own/fx.png", "image/png"),
                               ("/art/CREDITS.md", "text/markdown"), ("/", "text/html")]:
                with urlopen(base + path) as r:
                    self.assertTrue(r.headers["Content-Type"].startswith(kind), path)
            for path in ["/art/../see.py", "/art/%2e%2e/see.py", "/art/%2e%2e/%2e%2e/README.md", "/art/own", "/art/nothing.png"]:
                with self.assertRaises(HTTPError, msg=path) as e:
                    urlopen(base + path)
                self.assertEqual(e.exception.code, 404)
        finally:
            srv.shutdown()


if __name__ == "__main__":
    unittest.main()
