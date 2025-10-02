import tempfile
from fpdf import FPDF
import os

def save_pdf(summary: str) -> str:
    """
    Génère un PDF temporaire contenant le résumé et retourne son chemin.
    Utilise /tmp (compat Vercel + cloud functions).
    """
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    pdf.multi_cell(0, 10, summary)

    # fichier temporaire (Vercel supporte /tmp pour stockage éphémère)
    tmp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf", dir="/tmp")
    pdf.output(tmp_file.name)

    print(f"✅ Résumé exporté en PDF : {tmp_file.name}")
    return tmp_file.name
