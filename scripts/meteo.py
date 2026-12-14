"""Prévisions du jour et du lendemain (Open-Meteo, modèles Météo-France, données CC BY 4.0).

En saison, ajoute un bulletin neige : hauteur au sol estimée par modèle, pas mesurée sur les pistes.
"""
from datetime import date

import requests

URL = "https://api.open-meteo.com/v1/meteofrance"
LIEUX = {
    "Combrailles": [("Saint-Éloy-les-Mines", 46.16, 2.83), ("Saint-Gervais-d'Auvergne", 46.03, 2.82),
                    ("Pontaumur", 45.87, 2.68), ("Giat", 45.79, 2.48)],
    "France": [("Lille", 50.63, 3.06), ("Brest", 48.39, -4.49), ("Paris", 48.86, 2.35),
               ("Strasbourg", 48.57, 7.75), ("Lyon", 45.76, 4.84), ("Bordeaux", 44.84, -0.58),
               ("Toulouse", 43.60, 1.44), ("Marseille", 43.30, 5.37)],
}
URL_NEIGE = "https://api.open-meteo.com/v1/forecast"
# (nom, latitude, longitude, altitude en m) : milieu de domaine skiable
STATIONS = [("Super-Besse", 45.51, 2.86, 1500), ("Le Mont-Dore", 45.54, 2.81, 1500),
            ("Chastreix-Sancy", 45.52, 2.78, 1450), ("Le Lioran", 45.08, 2.75, 1500),
            ("Val-d'Isère", 45.45, 6.98, 2400), ("Chamonix", 45.93, 6.87, 2000),
            ("Les Deux Alpes", 45.00, 6.12, 2500), ("Saint-Lary", 42.82, 0.32, 1900)]
CIELS = {0: "ciel clair", 1: "peu nuageux", 2: "éclaircies", 3: "couvert", 45: "brouillard",
         48: "brouillard givrant", 51: "bruine", 53: "bruine", 55: "bruine", 56: "bruine verglaçante",
         57: "bruine verglaçante", 61: "pluie faible", 63: "pluie", 65: "forte pluie",
         66: "pluie verglaçante", 67: "pluie verglaçante", 71: "neige faible", 73: "neige",
         75: "forte neige", 77: "grésil", 80: "averses", 81: "averses", 82: "fortes averses",
         85: "averses de neige", 86: "fortes averses de neige", 95: "orages", 96: "orages avec grêle",
         99: "orages avec grêle"}


def ligne(nom: str, jour: dict, i: int) -> str:
    def v(cle, unite):
        x = jour[cle][i]
        return "?" if x is None else f"{x:g} {unite}"

    ciel = CIELS.get(jour["weather_code"][i], "temps non précisé")
    return (f"- {nom}, {jour['time'][i]} : {ciel}, de {v('temperature_2m_min', '°C')} à "
            f"{v('temperature_2m_max', '°C')}, pluie {v('precipitation_sum', 'mm')}, "
            f"neige {v('snowfall_sum', 'cm')}, rafales {v('wind_gusts_10m_max', 'km/h')}")


def releve_meteo() -> str:
    blocs = []
    for zone, lieux in LIEUX.items():
        r = requests.get(URL, timeout=30, params={
            "latitude": ",".join(str(l[1]) for l in lieux),
            "longitude": ",".join(str(l[2]) for l in lieux),
            "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_sum,"
                     "snowfall_sum,wind_gusts_10m_max",
            "timezone": "Europe/Paris", "forecast_days": 2,
        })
        r.raise_for_status()
        lignes = [ligne(nom, p["daily"], i) for (nom, _, _), p in zip(lieux, r.json()) for i in (0, 1)]
        blocs.append(f"### {zone}\n" + "\n".join(lignes))
    return "\n\n".join(blocs)


def saison_de_neige(jour: date) -> bool:
    return jour.month >= 11 or jour.month <= 4


def ligne_neige(nom: str, sol_m, fraiche_cm: list) -> str:
    sol = "hauteur inconnue" if sol_m is None else f"{round(sol_m * 100)} cm au sol (estimation)"
    a, d = ("?" if x is None else f"{x:g}" for x in fraiche_cm)
    return f"- {nom} : {sol}, neige fraîche {a} cm aujourd'hui et {d} cm demain"


def releve_neige() -> str:
    """Vide hors saison."""
    if not saison_de_neige(date.today()):
        return ""
    r = requests.get(URL_NEIGE, timeout=30, params={
        "latitude": ",".join(str(s[1]) for s in STATIONS),
        "longitude": ",".join(str(s[2]) for s in STATIONS),
        "elevation": ",".join(str(s[3]) for s in STATIONS),
        "current": "snow_depth", "daily": "snowfall_sum",
        "timezone": "Europe/Paris", "forecast_days": 2,
    })
    r.raise_for_status()
    lignes = [ligne_neige(s[0], p["current"].get("snow_depth"), p["daily"]["snowfall_sum"])
              for s, p in zip(STATIONS, r.json())]
    return "### Neige\n" + "\n".join(lignes)
