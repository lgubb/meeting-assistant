# api/upload.py
import os
import tempfile
import json
import requests
from http.server import BaseHTTPRequestHandler
from lib.process_audio import process_audio


class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        tmp_path = None
        try:
            # Récupérer le JSON reçu
            content_length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(content_length)
            data = json.loads(body.decode("utf-8"))

            audio_url = data.get("audio_url")
            recipient = data.get("recipient", "test@example.com")

            if not audio_url:
                self.send_response(400)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(b'{"error":"Missing audio_url"}')
                return

            # Téléchargement temporaire du fichier audio
            with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as tmp:
                r = requests.get(audio_url, stream=True)
                r.raise_for_status()
                for chunk in r.iter_content(chunk_size=8192):
                    if chunk:
                        tmp.write(chunk)
                tmp_path = tmp.name

            # Pipeline complet
            result = process_audio(tmp_path, recipient)

            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(result).encode("utf-8"))

        except Exception as e:
            self.send_response(500)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"error": str(e)}).encode("utf-8"))

        finally:
            if tmp_path and os.path.exists(tmp_path):
                os.remove(tmp_path)
