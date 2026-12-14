"""Prévisions du jour et du lendemain (Open-Meteo, modèles Météo-France, données CC BY 4.0)."""
import requests

URL = "https://api.open-meteo.com/v1/meteofrance"
LIEUX = {
    "Combrailles": [("Saint-Éloy-les-Mines", 46.16, 2.83), ("Saint-Gervais-d'Auvergne", 46.03, 2.82),
                    ("Pontaumur", 45.87, 2.68), ("Giat", 45.79, 2.48)],
    "France": [("Lille", 50.63, 3.06), ("Brest", 48.39, -4.49), ("Paris", 48.86, 2.35),
               ("Strasbourg", 48.57, 7.75), ("Lyon", 45.76, 4.84), ("Bordeaux", 44.84, -0.58),
               ("Toulouse", 43.60, 1.44), ("Marseille", 43.30, 5.37)],
}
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
