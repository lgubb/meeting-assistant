# api/zoom-webhook.py
import json, os, hmac, hashlib, time
from http.server import BaseHTTPRequestHandler

ZOOM_SECRET = os.getenv("ZOOM_SECRET", "")

class handler(BaseHTTPRequestHandler):
    def _send_json(self, code: int, obj: dict):
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(obj).encode("utf-8"))

    def do_GET(self):
        # Simple ping (utile pour healthcheck)
        self._send_json(200, {"status": "ok"})

    def do_POST(self):
        try:
            length = int(self.headers.get("Content-Length", 0))
            raw = self.rfile.read(length).decode("utf-8") if length else "{}"
            data = json.loads(raw or "{}")

            print("🔎 Headers:", dict(self.headers))
            print("🔎 Body:", data)

            # 1) Validation CRC (endpoint.url_validation)
            evt = data.get("event")
            plain = (data.get("payload") or {}).get("plainToken") or data.get("plainToken")
            if evt == "endpoint.url_validation" and plain:
                digest_hex = hmac.new(
                    ZOOM_SECRET.encode("utf-8"),
                    plain.encode("utf-8"),
                    hashlib.sha256
                ).hexdigest()

                self._send_json(200, {
                    "plainToken": plain,
                    "encryptedToken": digest_hex
                })
                return

            # 2) Vérification de la signature Zoom (x-zm-signature)
            ts = self.headers.get("x-zm-request-timestamp")
            sig = self.headers.get("x-zm-signature")

            if not ts or not sig:
                self._send_json(401, {"error": "Missing signature"})
                return

            message = f"v0:{ts}:{raw}".encode("utf-8")
            hash_for_verify = hmac.new(
                ZOOM_SECRET.encode("utf-8"),
                message,
                hashlib.sha256
            ).hexdigest()
            expected_signature = f"v0={hash_for_verify}"

            if sig != expected_signature:
                print("❌ Invalid signature")
                self._send_json(401, {"error": "Invalid signature"})
                return

            # 3) Événement validé ✅
            print("📩 Zoom Event:", json.dumps(data, indent=2))
            self._send_json(200, {"status": "ok"})

        except Exception as e:
            print("❌ Webhook error:", repr(e))
            self._send_json(500, {"error": str(e)})

