"""Transforme un script d'épisode (Markdown) en MP3.

Voix principale : edge-tts, voix native française (service Microsoft non officiel).
Secours : Piper (local au serveur, modèle fr_FR-siwis-medium, CC-BY 4.0).
Usage : python scripts/generer_mp3.py episodes/AAAA-MM-JJ.md sortie.mp3
"""
import asyncio
import os
import re
import shutil
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

VOIX_EDGE = os.environ.get("VOIX_EDGE", "fr-FR-DeniseNeural")  # voix native française
DEBIT_EDGE = os.environ.get("DEBIT_EDGE", "+5%")  # débit « journal radio »
GRAVE_EDGE = -6  # décalage de hauteur en Hz : voix un peu plus grave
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


def sections(markdown: str) -> list[tuple[str, str]]:
    """(titre, texte à lire) pour chaque rubrique « ## » ; le titre « # » va avec la première."""
    corps = re.split(r"(?m)^##\s*Sources\b", markdown)[0]
    entete, *blocs = re.split(r"(?m)^(?=## )", corps)
    if not blocs:
        return [("Épisode", texte_a_lire(corps))]
    # Le titre « # » (nom du podcast) n'est pas lu.
    blocs[0] = re.sub(r"(?m)^# .*$", "", entete) + blocs[0]
    rubriques = []
    for bloc in blocs:
        titre = re.search(r"(?m)^## +(.+)$", bloc).group(1).strip()
        # « Ouverture » reste un chapitre, mais le mot n'est pas dit.
        if titre == "Ouverture":
            bloc = re.sub(r"(?m)^## +Ouverture *$", "", bloc)
        rubriques.append((titre, texte_a_lire(bloc)))
    return rubriques


# (écart de débit en %, écart de hauteur en Hz) : attaque de rubrique, puis relances variées.
ATTAQUE = (5, 9)
NUANCES = [(-3, -5), (3, 4), (-1, -1), (4, 6), (-4, -3)]


def prosodie(rang: int) -> tuple[str, str]:
    """(débit, hauteur) du paragraphe : la voix relance en tête de rubrique puis varie."""
    base = int(DEBIT_EDGE.rstrip("%"))
    ecart, hauteur = ATTAQUE if rang == 0 else NUANCES[(rang - 1) % len(NUANCES)]
    return f"{base + ecart:+d}%", f"{hauteur + GRAVE_EDGE:+d}Hz"


def avec_edge(texte: str, brut: Path) -> None:
    import edge_tts

    async def lire() -> None:
        paragraphes = [p for p in texte.split("\n") if p.strip()]
        # Un titre seul reste avec le paragraphe suivant.
        if len(paragraphes) > 1 and len(paragraphes[0]) < 40:
            paragraphes[:2] = [f"{paragraphes[0]}\n{paragraphes[1]}"]
        with brut.open("wb") as sortie:
            for rang, paragraphe in enumerate(paragraphes):
                debit, hauteur = prosodie(rang)
                voix = edge_tts.Communicate(paragraphe, VOIX_EDGE, rate=debit, pitch=hauteur)
                async for morceau in voix.stream():
                    if morceau["type"] == "audio":
                        sortie.write(morceau["data"])

    asyncio.run(lire())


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


def echapper(valeur: str) -> str:
    return re.sub(r"([=;#\\])", r"\\\1", valeur)


def assembler(rubriques, synthese, extension: str, sortie: Path) -> None:
    """Lit chaque rubrique, les met bout à bout et écrit un MP3 avec un chapitre par rubrique."""
    with tempfile.TemporaryDirectory() as tmp:
        complet, meta = Path(tmp) / "complet.wav", Path(tmp) / "chapitres.txt"
        lignes, position = [";FFMETADATA1"], 0
        with wave.open(str(complet), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(44100)
            for i, (titre, texte) in enumerate(rubriques):
                brut, pcm = Path(tmp) / f"{i}{extension}", Path(tmp) / f"{i}.pcm.wav"
                synthese(texte, brut)
                subprocess.run(
                    ["ffmpeg", "-loglevel", "error", "-y", "-i", str(brut), "-ac", "1",
                     "-ar", "44100", "-c:a", "pcm_s16le", str(pcm)],
                    check=True,
                )
                with wave.open(str(pcm), "rb") as r:
                    images = r.getnframes()
                    w.writeframes(r.readframes(images))
                debut = position * 1000 // 44100
                position += images
                lignes += ["[CHAPTER]", "TIMEBASE=1/1000", f"START={debut}",
                           f"END={position * 1000 // 44100}", f"title={echapper(titre)}"]
        meta.write_text("\n".join(lignes) + "\n", encoding="utf-8")
        subprocess.run(
            ["ffmpeg", "-loglevel", "error", "-y", "-i", str(complet), "-i", str(meta),
             "-map", "0:a", "-map_metadata", "1", "-map_chapters", "1",
             "-af", "loudnorm=I=-16:TP=-1.5", "-ar", "44100", "-b:a", "96k",
             "-id3v2_version", "3", str(sortie)],
            check=True,
        )


def edge_verifie(texte: str, brut: Path) -> None:
    avec_edge(texte, brut)
    if brut.stat().st_size < 2_000:
        raise RuntimeError("audio edge-tts quasi vide")


def generer(source: Path, sortie: Path) -> str:
    rubriques = sections(source.read_text(encoding="utf-8"))
    parties = os.environ.get("DOSSIER_PARTIES")
    if parties:
        sons = {texte: Path(parties) / f"{i:02d}.wav" for i, (_, texte) in enumerate(rubriques)}
        if all(son.exists() for son in sons.values()):
            assembler(rubriques, lambda texte, brut: shutil.copy(sons[texte], brut), ".wav", sortie)
            return "qwen3"
        print("::warning::voix Qwen3 incomplète, secours edge-tts")
    try:
        assembler(rubriques, edge_verifie, ".mp3", sortie)
        return "edge-tts"
    except Exception as erreur:
        print(f"::warning::edge-tts indisponible ({erreur}), secours Piper")
        assembler(rubriques, avec_piper, ".wav", sortie)
        return "piper"


if __name__ == "__main__":
    src, dst = map(Path, sys.argv[1:3])
    print("Moteur utilisé :", generer(src, dst))
