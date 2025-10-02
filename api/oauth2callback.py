# api/oauth2callback.py
import json
import os
from http.server import BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
from google_auth_oauthlib.flow import Flow

class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        try:
            # Récupère ?code=... dans l'URL
            qs = parse_qs(urlparse(self.path).query)
            code = qs.get("code", [None])[0]

            if not code:
                self.send_response(400)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps({"error": "Missing code parameter"}).encode("utf-8"))
                return

            # Flow OAuth Google
            flow = Flow.from_client_secrets_file(
                "lib/credentials.json",
                scopes=["https://www.googleapis.com/auth/gmail.send"],
                redirect_uri="http://localhost:3000/api/oauth2callback",
            )
            flow.fetch_token(code=code)
            creds = flow.credentials

            # ✅ 1. Sauvegarde en local (dans ton projet)
            token_path = os.path.join(os.getcwd(), "token.json")
            try:
                with open(token_path, "w") as f:
                    f.write(creds.to_json())
                saved = True
            except Exception as e:
                saved = False
                print(f"❌ Impossible d'écrire le token localement : {e}")

            # ✅ 2. Réponse HTTP avec le contenu du token (backup manuel)
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({
                "message": "OAuth successful!",
                "saved_locally": saved,
                "token_path": token_path,
                "token_json": json.loads(creds.to_json())  # dump complet du token
            }, indent=2).encode("utf-8"))

        except Exception as e:
            self.send_response(500)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"error": str(e)}).encode("utf-8"))
