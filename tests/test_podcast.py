import sys
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
from generer_mp3 import texte_a_lire
from publier_flux import construire_flux, elaguer

BASE = "https://exemple.github.io/podcast"


def test_texte_sans_balises_ni_sources():
    md = "# Titre\n\n## Ski\nBonjour **à** toi, voir [ici](https://x.fr).\n\n## Sources\n- https://x.fr\n"
    assert texte_a_lire(md) == "Titre.\n\nSki.\nBonjour à toi, voir ici."


def test_texte_vide_refuse():
    import pytest
    with pytest.raises(ValueError):
        texte_a_lire("## Sources\n- a\n")


def test_elaguer_garde_les_plus_recents(tmp_path):
    for jour in ("01", "02", "03"):
        (tmp_path / f"2026-12-{jour}.mp3").write_bytes(b"x")
    elaguer(tmp_path, 2)
    assert sorted(p.name for p in tmp_path.glob("*.mp3")) == ["2026-12-02.mp3", "2026-12-03.mp3"]


def test_flux_valide_plus_recent_en_premier(tmp_path):
    (tmp_path / "2026-12-13.mp3").write_bytes(b"abc")
    (tmp_path / "2026-12-14.mp3").write_bytes(b"abcdef")
    racine = ET.fromstring(construire_flux(tmp_path, BASE))
    items = racine.findall("./channel/item")
    assert [i.findtext("guid") for i in items] == ["2026-12-14", "2026-12-13"]
    enc = items[0].find("enclosure")
    assert enc.attrib == {"url": f"{BASE}/2026-12-14.mp3", "length": "6", "type": "audio/mpeg"}
    assert items[0].findtext("pubDate").startswith("Mon, 14 Dec 2026")


def test_sections_une_par_rubrique_sans_sources():
    from generer_mp3 import sections

    md = "# Le Brief\n\n## Ouverture\nSalut.\n\n## Ski\nNeige.\n\n## Sources\n- x\n"
    assert sections(md) == [("Ouverture", "Salut."), ("Ski", "Ski.\nNeige.")]


def test_mp3_avec_un_chapitre_par_rubrique(tmp_path):
    import json
    import subprocess
    import wave

    from generer_mp3 import assembler

    def silence(texte, brut):
        with wave.open(str(brut), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(16000)
            w.writeframes(b"\x00\x00" * 16000 * (2 if "Neige" in texte else 1))

    sortie = tmp_path / "e.mp3"
    assembler([("Ouverture", "Salut."), ("Ski = neige", "Neige.")], silence, ".wav", sortie)
    infos = json.loads(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_chapters", "-of", "json", str(sortie)]))
    assert [c["tags"]["title"] for c in infos["chapters"]] == ["Ouverture", "Ski = neige"]
    assert round(float(infos["chapters"][1]["start_time"])) == 1
    assert round(float(infos["chapters"][1]["end_time"])) == 3


def test_repartir_couvre_tout_et_equilibre():
    from synthese_qwen import repartir

    lots = repartir([10, 100, 10, 10, 60, 10], 3)
    assert sorted(i for lot in lots for i in lot) == [0, 1, 2, 3, 4, 5]
    assert lots[0] == [1]


def test_decouper_en_blocs_courts_sans_perdre_de_texte():
    from synthese_qwen import decouper

    texte = "Une phrase. " * 60 + "\nDernière."
    blocs = decouper(texte, 200)
    assert all(len(b) <= 200 for b in blocs)
    assert " ".join(blocs).split() == texte.split()


def test_meteo_une_ligne_lisible():
    from meteo import ligne

    jour = {"time": ["2026-12-15"], "weather_code": [73], "temperature_2m_min": [-3.0],
            "temperature_2m_max": [1.5], "precipitation_sum": [None], "snowfall_sum": [4.2],
            "wind_gusts_10m_max": [50]}
    assert ligne("Giat", jour, 0) == (
        "- Giat, 2026-12-15 : neige, de -3 °C à 1.5 °C, pluie ?, neige 4.2 cm, rafales 50 km/h")


def test_un_titre_n_est_jamais_lu_seul():
    from synthese_qwen import decouper

    blocs = decouper("Biathlon.\nLe Grand-Bornand accueillait la Coupe du monde ce week-end, devant une foule nombreuse.")
    assert len(blocs) == 1 and blocs[0].startswith("Biathlon. Le Grand-Bornand")
    assert decouper("À demain.") == ["À demain."]


def test_une_semaine_d_episodes_gardee(tmp_path):
    from publier_flux import elaguer, episodes

    for jour in range(1, 10):
        (tmp_path / f"2026-12-{jour:02d}.mp3").write_bytes(b"x")
    elaguer(tmp_path)
    assert [m.stem for m in episodes(tmp_path)] == [f"2026-12-{j:02d}" for j in range(9, 2, -1)]


def test_le_nom_du_podcast_n_est_pas_lu_au_debut():
    from generer_mp3 import sections

    lu = sections("# Le Brief, lundi\n\n## Ouverture\nNous sommes lundi.\n\n## Ski\nDeux podiums.\n")
    assert "Le Brief" not in lu[0][1] and lu[0][1].startswith("Nous sommes")


def test_l_intonation_change_d_un_paragraphe_a_l_autre():
    from generer_mp3 import prosodie

    assert prosodie(0) != prosodie(1) != prosodie(2)


def test_l_intonation_a_au_moins_cinq_nuances():
    from generer_mp3 import prosodie
    assert len({prosodie(rang) for rang in range(6)}) >= 5


def test_bulletin_neige_seulement_en_hiver():
    from datetime import date
    from meteo import saison_de_neige

    assert saison_de_neige(date(2026, 12, 14)) and saison_de_neige(date(2027, 3, 1))
    assert not saison_de_neige(date(2027, 7, 14))


def test_ligne_neige_en_centimetres():
    from meteo import ligne_neige

    assert ligne_neige("Super-Besse", 0.42, [1.0, 3.5]) == (
        "- Super-Besse : 42 cm au sol (estimation), neige fraîche 1 cm aujourd'hui et 3.5 cm demain")
    assert "hauteur inconnue" in ligne_neige("Le Lioran", None, [None, None])


def test_saison_sportive():
    from datetime import date
    from variete import saison_sportive

    assert saison_sportive(date(2026, 12, 15)) == "hiver" and saison_sportive(date(2027, 3, 31)) == "hiver"
    assert saison_sportive(date(2027, 4, 1)) == "été" and saison_sportive(date(2027, 10, 31)) == "été"


def test_chevauchement_des_sources_entre_deux_episodes():
    from variete import chevauchement, sources

    hier = "## A\nx\n\n## Sources\n- https://www.a.fr/1\n- https://b.com/2\n"
    jour = "## A\nx\n\n## Sources\n- https://a.fr/9\n- https://c.org/3\n"
    assert sources(hier) == {"a.fr", "b.com"}
    assert chevauchement(sources(jour), sources(hier)) == 0.5
