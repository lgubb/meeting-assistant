import json
from http.server import BaseHTTPRequestHandler
from lib.pdf_export import export_pdf  # ta fonction qui génère un PDF

class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        try:
            content_length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(content_length)
            data = json.loads(body.decode("utf-8"))

            text = data.get("text")
            output_path = data.get("output_path", "output.pdf")

            if not text:
                self.send_response(400)
                self.end_headers()
                self.wfile.write(b'{"error":"text manquant"}')
                return

            export_pdf(text, output_path)

            self.send_response(200)
            self.end_headers()
            self.wfile.write(json.dumps({"pdf": output_path}).encode("utf-8"))

        except Exception as e:
            self.send_response(500)
            self.end_headers()
            self.wfile.write(json.dumps({"error": str(e)}).encode("utf-8"))
