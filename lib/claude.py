import os
import requests

ANTHROPIC_KEY = os.getenv("ANTHROPIC_API_KEY")
if not ANTHROPIC_KEY:
    raise ValueError("❌ Clé API Anthropic manquante.")

def summarize(text: str, model="claude-3-7-sonnet-20250219") -> str:
    url = "https://api.anthropic.com/v1/messages"
    headers = {
        "x-api-key": ANTHROPIC_KEY,
        "anthropic-version": "2023-06-01",
        "content-type": "application/json"
    }
    data = {
        "model": model,
        "max_tokens": 600,
        "system": """Tu es un assistant qui fait des comptes-rendus clairs de séances de coaching/thérapie.
Réponds TOUJOURS avec ce format, sans utiliser d'emoji :

Problème exprimé :
Recommandations données :
Prochaines étapes :
""",
        "messages": [{"role": "user", "content": text}]
    }

    res = requests.post(url, headers=headers, json=data)
    res.raise_for_status()
    return res.json()["content"][0]["text"]
