import json
from http.server import BaseHTTPRequestHandler
from lib.claude import summarize  # ta fonction qui appelle Claude

class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        try:
            content_length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(content_length)
            data = json.loads(body.decode("utf-8"))

            text = data.get("text")
            if not text:
                self.send_response(400)
                self.end_headers()
                self.wfile.write(b'{"error":"text manquant"}')
                return

            summary = summarize(text)

            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"summary": summary}).encode("utf-8"))

        except Exception as e:
            self.send_response(500)
            self.end_headers()
            self.wfile.write(json.dumps({"error": str(e)}).encode("utf-8"))
