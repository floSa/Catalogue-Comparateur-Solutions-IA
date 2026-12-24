"""
Téléchargement des sources, sans jamais abîmer ce qu'on a déjà.

Le cache n'est remplacé qu'après une réponse complète et lisible : une panne, un
délai dépassé ou une page d'erreur laissent l'ancien fichier intact et arrêtent le
script.
"""
from __future__ import annotations

import urllib.request
from pathlib import Path

AGENT = "Mozilla/5.0 (tandem-ai)"
DELAI = 90  # secondes ; sans lui, une source muette bloque le script sans fin


def lire(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": AGENT})
    with urllib.request.urlopen(req, timeout=DELAI) as r:
        return r.read()


def telecharger(url: str, dest: Path, verifier=None) -> Path:
    """Écrit `url` dans `dest`. `verifier(octets)` lève si le contenu est inattendu."""
    data = lire(url)
    if not data:
        raise ValueError(f"réponse vide : {url}")
    if verifier:
        verifier(data)
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_name(dest.name + ".tmp")
    tmp.write_bytes(data)
    tmp.replace(dest)
    return dest
