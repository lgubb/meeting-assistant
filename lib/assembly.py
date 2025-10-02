import requests
import time
import os

ASSEMBLY_KEY = os.getenv("ASSEMBLY_API_KEY")
if not ASSEMBLY_KEY:
    raise ValueError("❌ Clé API AssemblyAI manquante.")

def read_file(file_path, chunk_size=5_242_880):
    """Lecture en chunks (5 Mo) pour upload robuste"""
    with open(file_path, "rb") as f:
        while True:
            data = f.read(chunk_size)
            if not data:
                break
            yield data

def transcribe(file_path: str, language="fr") -> str:
    headers = {"authorization": ASSEMBLY_KEY}

    print("⏳ Upload du fichier audio...")
    upload_res = requests.post(
        "https://api.assemblyai.com/v2/upload",
        headers=headers,
        data=read_file(file_path)
    )
    upload_res.raise_for_status()
    audio_url = upload_res.json()["upload_url"]
    print("✅ Upload terminé")

    transcript_req = {
        "audio_url": audio_url,
        "speaker_labels": True,
        "language_code": language,
        "format_text": True,
    }

    res = requests.post(
        "https://api.assemblyai.com/v2/transcript",
        headers=headers,
        json=transcript_req
    )
    res.raise_for_status()
    transcript_id = res.json().get("id")

    if not transcript_id:
        raise RuntimeError(f"❌ Pas d’ID reçu: {res.json()}")

    print("⏳ Transcription en cours...")
    while True:
        status = requests.get(
            f"https://api.assemblyai.com/v2/transcript/{transcript_id}",
            headers=headers
        ).json()

        if status["status"] == "completed":
            print("✅ Transcription terminée")
            return status["text"]

        if status["status"] == "error":
            raise RuntimeError(f"Erreur AssemblyAI: {status['error']}")

        time.sleep(5)
