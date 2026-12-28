import importlib.util
import os
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

ROOT_DIR = os.path.dirname(os.path.abspath(__file__))


def _load_lambda_module(name, relative_path):
    full_path = os.path.join(ROOT_DIR, relative_path)
    spec = importlib.util.spec_from_file_location(name, full_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


shorten_lambda = _load_lambda_module("linksnip_shorten", "lambda/shorten.py")
redirect_lambda = _load_lambda_module("linksnip_redirect", "lambda/redirect.py")
stats_lambda = _load_lambda_module("linksnip_stats", "lambda/stats.py")


class LinkSnipHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=ROOT_DIR, **kwargs)

    def _send_lambda_response(self, res):
        status = res.get("statusCode", 200)
        headers = res.get("headers", {})
        body = res.get("body", "")

        self.send_response(status)
        for k, v in headers.items():
            self.send_header(k, v)
        self.end_headers()
        if body:
            self.wfile.write(body.encode("utf-8"))

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET,POST,OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_POST(self):
        path = urlparse(self.path).path
        if path == "/shorten":
            length = int(self.headers.get("Content-Length", "0"))
            raw_body = self.rfile.read(length).decode("utf-8") if length else "{}"
            event = {"httpMethod": "POST", "body": raw_body}
            res = shorten_lambda.lambda_handler(event)
            self._send_lambda_response(res)
            return

        self.send_error(404, "Not Found")

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path

        if path.startswith("/stats/"):
            code = path[len("/stats/"):].strip("/")
            event = {"httpMethod": "GET", "pathParameters": {"code": code}}
            res = stats_lambda.lambda_handler(event)
            self._send_lambda_response(res)
            return

        if path in ("/", "/index.html", "/style.css", "/script.js", "/links.json"):
            return super().do_GET()

        code = path.strip("/")
        if code:
            event = {"httpMethod": "GET", "pathParameters": {"code": code}}
            res = redirect_lambda.lambda_handler(event)
            self._send_lambda_response(res)
            return

        return super().do_GET()


def main():
    os.environ.setdefault("USE_LOCAL_DB", "1")
    port = int(os.environ.get("PORT", "8000"))
    server = ThreadingHTTPServer(("127.0.0.1", port), LinkSnipHandler)
    print(f"LinkSnip local server running at http://127.0.0.1:{port}")
    server.serve_forever()


if __name__ == "__main__":
    main()
