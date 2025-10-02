# api/assembly_endpoint.py
import json
from http.server import BaseHTTPRequestHandler
from lib.assembly import transcribe

class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        try:
            content_length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(content_length)
            data = json.loads(body.decode("utf-8"))

            file_path = data.get("file_path")
            if not file_path:
                self.send_response(400)
                self.end_headers()
                self.wfile.write(b'{"error":"file_path manquant"}')
                return

            text = transcribe(file_path)

            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"text": text}).encode("utf-8"))

        except Exception as e:
            self.send_response(500)
            self.end_headers()
            self.wfile.write(json.dumps({"error": str(e)}).encode("utf-8"))
