import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
from collecter_flux import lire_liste, nettoyer, extraire

LISTE = """# Flux
## Sport
- Handball : https://a.fr/feed/
- Ski alpin : pas de flux
## Tech
- B : https://b.fr/feed  (recouper)
## Écartés (ne pas contourner)
Untel, https://interdit.fr/feed
"""

MAINTENANT = datetime(2026, 12, 14, 6, tzinfo=timezone.utc)


def rss(*articles):
    corps = "".join(
        f"<item><title>{t}</title><link>https://a.fr/{t}</link>"
        f"<pubDate>{(MAINTENANT - timedelta(hours=h)):%a, %d %b %Y %H:%M:%S} +0000</pubDate>"
        f"<description>&lt;p&gt;{'mot ' * 300}&lt;/p&gt;</description></item>"
        for t, h in articles
    )
    return f"<rss version='2.0'><channel><title>x</title>{corps}</channel></rss>".encode()


def test_liste_sans_les_ecartes():
    assert lire_liste(LISTE) == [("Sport", "https://a.fr/feed/"), ("Tech", "https://b.fr/feed")]


def test_nettoyer_retire_le_html_et_coupe():
    assert nettoyer("<p>Bonjour&nbsp;<b>toi</b></p>\n## faux titre") == "Bonjour toi ## faux titre"
    assert len(nettoyer("mot " * 300)) <= 501


def test_extraire_garde_les_recents_seulement():
    articles = extraire(rss(("neuf", 2), ("vieux", 100)), MAINTENANT)
    assert [a["titre"] for a in articles] == ["neuf"]
    assert articles[0]["lien"] == "https://a.fr/neuf"
    assert len(articles[0]["resume"]) <= 501


def test_un_chapeau_maigre_est_complete_par_le_debut_de_la_page():
    from collecter_flux import debut_article

    page = "<nav><p>Menu</p></nav><p>Court.</p><p>" + "Le skieur remporte la course devant deux rivaux. " * 20 + "</p>"
    extrait = debut_article(page)
    assert extrait.startswith("Le skieur") and len(extrait) <= 501 and "Menu" not in extrait
