from http.server import BaseHTTPRequestHandler, HTTPServer
import importlib.util


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


shorten_mod = _load("lambda/shorten.py", "shorten")
redirect_mod = _load("lambda/redirect.py", "redirect")


class Handler(BaseHTTPRequestHandler):
    def _send_lambda_response(self, resp):
        self.send_response(resp["statusCode"])
        for k, v in (resp.get("headers") or {}).items():
            self.send_header(k, v)
        self.end_headers()
        body = resp.get("body") or ""
        if body:
            self.wfile.write(body.encode("utf-8"))

    def do_OPTIONS(self):
        self._send_lambda_response(
            shorten_mod.lambda_handler({"requestContext": {"http": {"method": "OPTIONS"}}}, None)
        )

    def do_POST(self):
        if self.path != "/shorten":
            self.send_response(404)
            self.end_headers()
            return
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length).decode("utf-8") if length else "{}"
        event = {"requestContext": {"http": {"method": "POST"}}, "body": raw}
        self._send_lambda_response(shorten_mod.lambda_handler(event, None))

    def do_GET(self):
        code = self.path.lstrip("/")
        event = {"pathParameters": {"code": code}}
        self._send_lambda_response(redirect_mod.lambda_handler(event, None))


if __name__ == "__main__":
    print("Running local LinkSnip API on http://127.0.0.1:8000")
    HTTPServer(("127.0.0.1", 8000), Handler).serve_forever()
