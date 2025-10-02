from lib.assembly import transcribe
from lib.claude import summarize
from lib.pdf_export import save_pdf
from lib.mailer import send_email

def process_audio(file_path: str, recipient: str):
    # 1. Transcription
    transcript = transcribe(file_path)

    # 2. Résumé
    summary = summarize(transcript)

    # 3. Génération PDF
    pdf_file = save_pdf(summary)  # retourne le chemin ou buffer du PDF

    # 4. Envoi email
    send_email(
    to_email=recipient,
    subject="Compte rendu de séance",
    content=summary,
    pdf_file="/tmp/resume.pdf"
)


    # 5. Retour JSON (pour l’endpoint /api/process)
    return {
        "ok": True,
        "recipient": recipient,
        "summary": summary,
        "pdf": pdf_file
    }
