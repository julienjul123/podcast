"""Transforme un script d'épisode (Markdown) en MP3.

Voix principale : edge-tts (voix neuronale Microsoft, service non officiel).
Secours : Piper (local au serveur, modèle fr_FR-siwis-medium, CC-BY 4.0).
Usage : python scripts/generer_mp3.py episodes/AAAA-MM-JJ.md sortie.mp3
"""
import asyncio
import os
import re
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

VOIX_EDGE = os.environ.get("VOIX_EDGE", "fr-FR-HenriNeural")
DEBIT_EDGE = os.environ.get("DEBIT_EDGE", "+8%")  # débit « journal radio »
VOIX_PIPER = os.environ.get("VOIX_PIPER", "fr_FR-siwis-medium")


def texte_a_lire(markdown: str) -> str:
    """Retire la section Sources, le Markdown et les liens."""
    corps = re.split(r"(?m)^##\s*Sources\b", markdown)[0]
    corps = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", corps)
    corps = corps.replace("**", "").replace("*", "")
    lignes = [
        l.lstrip("# ").strip() + "." if l.startswith("#") else l.strip()
        for l in corps.splitlines()
    ]
    texte = re.sub(r"\n{3,}", "\n\n", "\n".join(lignes)).strip()
    if not texte:
        raise ValueError("script vide : rien à lire")
    return texte


def avec_edge(texte: str, brut: Path) -> None:
    import edge_tts

    asyncio.run(edge_tts.Communicate(texte, VOIX_EDGE, rate=DEBIT_EDGE).save(str(brut)))


def avec_piper(texte: str, brut: Path) -> None:
    from piper import PiperVoice

    dossier = Path(os.environ.get("DOSSIER_VOIX", "voix"))
    modele = dossier / f"{VOIX_PIPER}.onnx"
    if not modele.exists():
        dossier.mkdir(parents=True, exist_ok=True)
        subprocess.run(
            [sys.executable, "-m", "piper.download_voices", VOIX_PIPER,
             "--download-dir", str(dossier)],
            check=True,
        )
    voix = PiperVoice.load(str(modele))
    with wave.open(str(brut), "wb") as w:
        voix.synthesize_wav(texte, w)


def generer(source: Path, sortie: Path) -> str:
    texte = texte_a_lire(source.read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory() as tmp:
        try:
            brut, moteur = Path(tmp) / "brut.mp3", "edge-tts"
            avec_edge(texte, brut)
            if brut.stat().st_size < 10_000:
                raise RuntimeError("audio edge-tts quasi vide")
        except Exception as erreur:
            print(f"::warning::edge-tts indisponible ({erreur}), secours Piper")
            brut, moteur = Path(tmp) / "brut.wav", "piper"
            avec_piper(texte, brut)
        subprocess.run(
            ["ffmpeg", "-loglevel", "error", "-y", "-i", str(brut),
             "-af", "loudnorm=I=-16:TP=-1.5", "-ar", "44100", "-b:a", "96k",
             str(sortie)],
            check=True,
        )
    return moteur


if __name__ == "__main__":
    src, dst = map(Path, sys.argv[1:3])
    print("Moteur utilisé :", generer(src, dst))
