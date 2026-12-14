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
