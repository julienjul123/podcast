"""Lit une partie des rubriques d'un épisode avec Qwen3-TTS (Apache 2.0).

Usage : python scripts/synthese_qwen.py episodes/AAAA-MM-JJ.md DOSSIER PARTIE NB_PARTIES
Écrit DOSSIER/NN.wav, NN étant le numéro de la rubrique. Réglages : scripts/voix.json.
"""
import json
import re
import sys
from pathlib import Path

from generer_mp3 import sections


def repartir(tailles: list[int], nb: int) -> list[list[int]]:
    """Répartit les rubriques en nb lots de longueur voisine (les plus longues d'abord)."""
    lots, poids = [[] for _ in range(nb)], [0] * nb
    for i in sorted(range(len(tailles)), key=lambda i: -tailles[i]):
        k = poids.index(min(poids))
        lots[k].append(i)
        poids[k] += tailles[i]
    return lots


def decouper(texte: str, limite: int = 400) -> list[str]:
    """Blocs d'au plus « limite » caractères, coupés entre deux phrases ou paragraphes."""
    blocs, titre = [], ""
    for paragraphe in texte.split("\n"):
        # Lu seul, un titre d'un ou deux mots peut sortir avec l'accent anglais : on le colle à la suite.
        if len(paragraphe.strip()) < 40:
            titre = f"{titre} {paragraphe.strip()}".strip()
            continue
        paragraphe, titre = f"{titre} {paragraphe.strip()}".strip(), ""
        courant = ""
        for phrase in re.split(r"(?<=[.!?…])\s+", paragraphe.strip()):
            if courant and len(courant) + len(phrase) + 1 > limite:
                blocs.append(courant)
                courant = ""
            courant = f"{courant} {phrase}".strip()
        if courant:
            blocs.append(courant)
    if titre:
        blocs.append(titre)
    return blocs


def main(source: Path, dossier: Path, partie: int, nb: int) -> None:
    rubriques = sections(source.read_text(encoding="utf-8"))
    lot = repartir([len(texte) for _, texte in rubriques], nb)[partie]
    dossier.mkdir(parents=True, exist_ok=True)
    if not lot:
        return

    import numpy as np
    import soundfile as sf
    import torch
    from qwen_tts import Qwen3TTSModel

    reglages = json.loads(Path(__file__).with_name("voix.json").read_text(encoding="utf-8"))
    modele = Qwen3TTSModel.from_pretrained(
        "Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice", device_map="cpu", dtype=torch.float32
    )
    for i in lot:
        morceaux = []
        for bloc in decouper(rubriques[i][1]):
            sons, hz = modele.generate_custom_voice(
                text=bloc, language="French",
                speaker=reglages["locuteur"], instruct=reglages["consigne"],
            )
            morceaux += [sons[0], np.zeros(int(hz * 0.35), dtype=sons[0].dtype)]
        sf.write(dossier / f"{i:02d}.wav", np.concatenate(morceaux), hz)
        print(f"rubrique {i} lue : {rubriques[i][0]}", flush=True)


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]))
