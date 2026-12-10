
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs

from src.calculator import add


class CalculatorHandler(BaseHTTPRequestHandler):

    def send_json(self, status_code, data):
        response = json.dumps(data).encode("utf-8")

        self.send_response(status_code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(response)))
        self.end_headers()
        self.wfile.write(response)

    def do_GET(self):
        parsed = urlparse(self.path)

        if parsed.path == "/health":
            self.send_json(200, {"status": "ok"})
            return

        if parsed.path == "/add":
            params = parse_qs(parsed.query)

            try:
                a = float(params["a"][0])
                b = float(params["b"][0])

                result = add(a, b)

                self.send_json(200, {"result": result})

            except (KeyError, IndexError, ValueError):
                self.send_json(
                    400,
                    {"error": "Invalid parameters"}
                )
            return

        self.send_json(404, {"error": "Not found"})


if __name__ == "__main__":
    server = HTTPServer(
        ("0.0.0.0", 8080),
        CalculatorHandler
    )

    print("Server started on port 8080")
    server.serve_forever()
