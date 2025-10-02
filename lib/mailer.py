import base64
import json
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

# Scopes Gmail nécessaires
SCOPES = ["https://www.googleapis.com/auth/gmail.send"]

def load_credentials():
    """
    Charge les credentials depuis token.json.
    Rafraîchit le token si besoin avec credentials.json.
    """
    creds = None
    if creds is None and creds_valid():
        creds = Credentials.from_authorized_user_file("token.json", SCOPES)

    # Si le token est expiré mais rafraîchissable
    if creds and creds.expired and creds.refresh_token:
        creds.refresh(Request())

    if not creds or not creds.valid:
        raise Exception("❌ Pas de credentials valides. Lance le flow OAuth d'abord.")

    return creds

def creds_valid():
    """Vérifie si token.json existe et est lisible"""
    try:
        with open("token.json", "r") as f:
            json.load(f)
        return True
    except FileNotFoundError:
        return False

def send_email(to_email: str, subject: str, content: str, pdf_file: str = None):
    """
    Envoie un email avec Gmail API en utilisant token.json
    Texte dans le corps + PDF en pièce jointe (si fourni).
    """
    creds = load_credentials()
    service = build("gmail", "v1", credentials=creds)

    # Message multipart (texte + pièces jointes)
    message = MIMEMultipart()
    message["to"] = to_email
    message["from"] = "meeting@visiomemo.fr"
    message["subject"] = subject

    # Corps texte
    message.attach(MIMEText(content, "plain", "utf-8"))

    # Si un PDF est fourni → pièce jointe
    if pdf_file and os.path.exists(pdf_file):
        with open(pdf_file, "rb") as f:
            mime_base = MIMEBase("application", "pdf")
            mime_base.set_payload(f.read())
            encoders.encode_base64(mime_base)
            mime_base.add_header(
                "Content-Disposition",
                f"attachment; filename={os.path.basename(pdf_file)}"
            )
            message.attach(mime_base)

    # Encoder en base64
    raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode("utf-8")

    # Appel Gmail API
    try:
        sent_message = service.users().messages().send(
            userId="me",
            body={"raw": raw_message}
        ).execute()

        print(f"✅ Email envoyé à {to_email}, ID: {sent_message['id']}")
        return sent_message
    except Exception as e:
        print(f"❌ Erreur envoi email: {e}")
        raise
