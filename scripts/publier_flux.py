"""Garde les derniers épisodes et (re)construit le flux podcast feed.xml.

Usage : python scripts/publier_flux.py DOSSIER_SITE URL_DE_BASE
"""
import sys
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import format_datetime
from pathlib import Path

GARDER = 7  # une semaine
ITUNES = "http://www.itunes.com/dtds/podcast-1.0.dtd"
ET.register_namespace("itunes", ITUNES)


def episodes(dossier: Path) -> list[Path]:
    """MP3 nommés AAAA-MM-JJ.mp3, du plus récent au plus ancien."""
    return sorted(dossier.glob("????-??-??.mp3"), reverse=True)


def elaguer(dossier: Path, garder: int = GARDER) -> None:
    for ancien in episodes(dossier)[garder:]:
        ancien.unlink()


def construire_flux(dossier: Path, base: str) -> bytes:
    rss = ET.Element("rss", version="2.0")
    canal = ET.SubElement(rss, "channel")
    for balise, valeur in (
        ("title", "Le Brief du matin"),
        ("link", base),
        ("language", "fr"),
        ("description", "L'actualité du jour, sans politique ni football."),
    ):
        ET.SubElement(canal, balise).text = valeur
    ET.SubElement(canal, f"{{{ITUNES}}}block").text = "Yes"  # hors annuaires
    for mp3 in episodes(dossier):
        jour = datetime.strptime(mp3.stem, "%Y-%m-%d").replace(hour=6, tzinfo=timezone.utc)
        item = ET.SubElement(canal, "item")
        ET.SubElement(item, "title").text = f"Le Brief du {jour:%d/%m/%Y}"
        ET.SubElement(item, "guid", isPermaLink="false").text = mp3.stem
        ET.SubElement(item, "pubDate").text = format_datetime(jour)
        ET.SubElement(
            item, "enclosure", url=f"{base}/{mp3.name}",
            length=str(mp3.stat().st_size), type="audio/mpeg",
        )
    return ET.tostring(rss, encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    site, base = Path(sys.argv[1]), sys.argv[2].rstrip("/")
    elaguer(site)
    (site / "feed.xml").write_bytes(construire_flux(site, base))
    print(f"{len(episodes(site))} épisode(s) dans le flux")
