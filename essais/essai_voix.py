"""Lit le même texte avec un moteur de synthèse vocale, pour comparer à l'oreille.

Usage : python essais/essai_voix.py MOTEUR DOSSIER_SORTIE
"""
import asyncio
import subprocess
import sys
import tempfile
import time
import wave
from pathlib import Path

TEXTE = Path(__file__).with_name("texte.txt").read_text(encoding="utf-8").strip()


def edge(dossier):
    import edge_tts

    for voix in ("fr-FR-VivienneMultilingualNeural", "fr-FR-RemyMultilingualNeural",
                 "fr-FR-DeniseNeural", "fr-FR-HenriNeural"):
        brut = dossier / f"edge-{voix.split('-')[2].replace('MultilingualNeural', '').replace('Neural', '')}.mp3"
        asyncio.run(edge_tts.Communicate(TEXTE, voix, rate="+8%").save(str(brut)))


def piper(dossier):
    from piper import PiperVoice

    for nom in ("fr_FR-siwis-medium", "fr_FR-tom-medium", "fr_FR-upmc-medium"):
        voix_dir = Path(tempfile.mkdtemp())
        subprocess.run([sys.executable, "-m", "piper.download_voices", nom,
                        "--download-dir", str(voix_dir)], check=True)
        with wave.open(str(dossier / f"piper-{nom.split('-')[1]}.wav"), "wb") as w:
            PiperVoice.load(str(voix_dir / f"{nom}.onnx")).synthesize_wav(TEXTE, w)


def kokoro(dossier):
    import numpy as np
    import soundfile as sf
    from kokoro import KPipeline

    morceaux = [np.asarray(r.audio) for r in KPipeline(lang_code="f")(TEXTE, voice="ff_siwis", speed=1.08)]
    sf.write(dossier / "kokoro-siwis.wav", np.concatenate(morceaux), 24000)


def pocket(dossier):
    import scipy.io.wavfile
    from pocket_tts import TTSModel

    modele = TTSModel.load_model(language="french_24l")
    etat = modele.get_state_for_audio_prompt("estelle")
    audio = modele.generate_audio(etat, TEXTE)
    scipy.io.wavfile.write(dossier / "pocket-estelle.wav", modele.sample_rate, audio.numpy())


def supertonic(dossier):
    from supertonic import TTS

    tts = TTS(auto_download=True)
    for nom in ("F1", "M1"):
        son, _ = tts.synthesize(TEXTE, voice_style=tts.get_voice_style(voice_name=nom), lang="fr")
        tts.save_audio(son, str(dossier / f"supertonic-{nom}.wav"))


def qwen3(dossier):
    import soundfile as sf
    import torch
    from qwen_tts import Qwen3TTSModel

    def charger(nom):
        return Qwen3TTSModel.from_pretrained(f"Qwen/Qwen3-TTS-12Hz-1.7B-{nom}", device_map="cpu", dtype=torch.float32)

    consigne = "Ton de journal radio français : vivant, dynamique, articulé."
    modele = charger("CustomVoice")
    for nom in ("Serena", "Ryan"):
        sons, hz = modele.generate_custom_voice(text=TEXTE, language="French", speaker=nom, instruct=consigne)
        sf.write(dossier / f"qwen3-{nom}.wav", sons[0], hz)
    del modele
    sons, hz = charger("VoiceDesign").generate_voice_design(
        text=TEXTE, language="French",
        instruct="Femme française, sans accent étranger, journaliste radio, voix chaleureuse, dynamique et articulée.")
    sf.write(dossier / "qwen3-voix-dessinee.wav", sons[0], hz)


if __name__ == "__main__":
    moteur, sortie = sys.argv[1], Path(sys.argv[2])
    sortie.mkdir(parents=True, exist_ok=True)
    debut = time.time()
    with tempfile.TemporaryDirectory() as tmp:
        globals()[moteur](Path(tmp))
        duree_calcul, sons = time.time() - debut, sorted(Path(tmp).iterdir())
        for son in sons:
            cible = sortie / f"{son.stem}.mp3"
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(son), "-af",
                            "loudnorm=I=-16:TP=-1.5", "-ar", "44100", "-b:a", "96k", str(cible)], check=True)
    with (sortie / "temps.txt").open("a") as f:
        f.write(f"{moteur}: {duree_calcul:.0f} s pour {len(sons)} extrait(s), installation exclue\n")
