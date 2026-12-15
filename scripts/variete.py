"""Variété des épisodes : saison sportive et recoupement avec les épisodes précédents."""
import re
from datetime import date

HIVER = ("ski alpin, biathlon, ski de fond, saut et combiné, freeski, snowboard, patinage, hockey sur glace, "
         "bobsleigh, luge, skeleton, curling, ski-alpinisme, handball, rugby")
ETE = ("athlétisme, natation, cyclisme (Tour de France, classiques), tennis, golf, voile, surf, "
       "escalade, triathlon, sports mécaniques, rugby (tournées), handball (compétitions d'été)")


def saison_sportive(jour: date) -> str:
    """« hiver » de novembre à mars, « été » d'avril à octobre."""
    return "hiver" if jour.month >= 11 or jour.month <= 3 else "été"


def rubriques(markdown: str) -> set[str]:
    corps = re.split(r"(?m)^##\s*Sources\b", markdown)[0]
    return {t.strip() for t in re.findall(r"(?m)^## +(.+)$", corps)}


def sources(markdown: str) -> set[str]:
    """Domaines cités sous « ## Sources »."""
    fin = re.split(r"(?m)^##\s*Sources\b", markdown)[-1]
    return set(re.findall(r"https?://(?:www\.)?([^/\s)]+)", fin))


def chevauchement(a: set, b: set) -> float:
    """Part des éléments de a déjà présents dans b."""
    return len(a & b) / len(a) if a else 0.0
