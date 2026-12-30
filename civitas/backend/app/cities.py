"""Registre des villes et des services suivis par Civitas.

Chaque service correspond à UNE série temporelle réelle :
  freq  "W" (hebdomadaire), "M" (mensuelle) ou "A" (annuelle)
  loader + args : fonction de chargement dans app.data
  category : eau | electricite | gaz | dechets | citoyens  (pilote icônes/couleurs)
"""
from __future__ import annotations

SOCRATA = {
    "new-york": {"domain": "data.cityofnewyork.us", "dataset": "erm2-nwe9", "date_field": "created_date"},
    "chicago": {"domain": "data.cityofchicago.org", "dataset": "v6vf-nfxy", "date_field": "created_date"},
    "san-francisco": {"domain": "data.sf.gov", "dataset": "vw6y-z8j6", "date_field": "requested_datetime"},
}

_SRC_NYC = "NYC Open Data — 311 Service Requests (erm2-nwe9)"
_SRC_CHI = "Chicago Data Portal — 311 Service Requests (v6vf-nfxy)"
_SRC_SF = "DataSF — 311 Cases (vw6y-z8j6)"
_SRC_ORE = "Agence ORE — consommation annuelle d'électricité et de gaz par commune"
_SRC_ROUEN_EAU = "Métropole Rouen Normandie — énergie du service de l'eau (conso_eau)"
_SRC_RENNES = "Rennes Métropole — statistiques de collecte des déchets"


def _ore(city: str) -> list[dict]:
    return [
        {"id": "electricite", "label": "Électricité (tous secteurs)", "category": "electricite",
         "unit": "GWh", "freq": "A", "loader": "ore", "args": {"city": city, "filiere": "Electricité"},
         "source": _SRC_ORE},
        {"id": "gaz", "label": "Gaz naturel (tous secteurs)", "category": "gaz",
         "unit": "GWh", "freq": "A", "loader": "ore", "args": {"city": city, "filiere": "Gaz"},
         "source": _SRC_ORE},
    ]


CITIES: dict[str, dict] = {
    "new-york": {
        "name": "New York", "country": "États-Unis", "lat": 40.7128, "lon": -74.0060,
        "holidays": "US",
        "services": [
            {"id": "demandes", "label": "Demandes citoyennes (311)", "category": "citoyens",
             "unit": "demandes", "freq": "W", "loader": "socrata_weekly",
             "args": {"file": "nyc_311_total.csv"}, "source": _SRC_NYC, "where": None},
            {"id": "proprete", "label": "Propreté & déchets (DSNY)", "category": "dechets",
             "unit": "signalements", "freq": "W", "loader": "socrata_weekly",
             "args": {"file": "nyc_311_dsny.csv"}, "source": _SRC_NYC + " — agence DSNY",
             "where": "agency='DSNY'"},
            {"id": "eau", "label": "Eau & assainissement (DEP)", "category": "eau",
             "unit": "signalements", "freq": "W", "loader": "socrata_weekly",
             "args": {"file": "nyc_311_dep.csv"}, "source": _SRC_NYC + " — agence DEP",
             "where": "agency='DEP'"},
        ],
    },
    "chicago": {
        "name": "Chicago", "country": "États-Unis", "lat": 41.8781, "lon": -87.6298,
        "holidays": "US",
        "services": [
            {"id": "demandes", "label": "Demandes citoyennes (311)", "category": "citoyens",
             "unit": "demandes", "freq": "W", "loader": "socrata_weekly",
             "args": {"file": "chicago_311_total.csv"}, "source": _SRC_CHI, "where": None},
        ],
    },
    "san-francisco": {
        "name": "San Francisco", "country": "États-Unis", "lat": 37.7749, "lon": -122.4194,
        "holidays": "US",
        "services": [
            {"id": "demandes", "label": "Demandes citoyennes (311)", "category": "citoyens",
             "unit": "demandes", "freq": "W", "loader": "socrata_weekly",
             "args": {"file": "sf_311_total.csv"}, "source": _SRC_SF, "where": None},
        ],
    },
    "rennes": {
        "name": "Rennes Métropole", "country": "France", "lat": 48.1173, "lon": -1.6778,
        "holidays": "FR",
        "services": [
            {"id": "dechets", "label": "Déchets collectés (total)", "category": "dechets",
             "unit": "kg/hab", "freq": "A", "loader": "waste", "args": {"col": "COLL_DECHETS_ENS_HAB"},
             "source": _SRC_RENNES},
            {"id": "om", "label": "Ordures ménagères résiduelles", "category": "dechets",
             "unit": "kg/hab", "freq": "A", "loader": "waste", "args": {"col": "COLL_OM_HAB"},
             "source": _SRC_RENNES},
            {"id": "recyclables", "label": "Collecte sélective (recyclables)", "category": "dechets",
             "unit": "kg/hab", "freq": "A", "loader": "waste", "args": {"col": "COLL_DMREC_HAB"},
             "source": _SRC_RENNES},
        ] + _ore("rennes"),
    },
    "rouen": {
        "name": "Rouen Normandie", "country": "France", "lat": 49.4432, "lon": 1.0999,
        "holidays": "FR",
        "services": [
            {"id": "eau-pompage", "label": "Stations de pompage — électricité (moy. 3 mois)", "category": "eau",
             "unit": "MWh/mois", "freq": "M", "loader": "rouen_water",
             "args": {"fluide": "Electricite", "type": "station_de_pompage", "smooth": 3}, "source": _SRC_ROUEN_EAU},
            {"id": "eau-production", "label": "Usines de production d'eau — électricité (moy. 3 mois)", "category": "eau",
             "unit": "MWh/mois", "freq": "M", "loader": "rouen_water",
             "args": {"fluide": "Electricite", "type": "production", "smooth": 3}, "source": _SRC_ROUEN_EAU},
        ] + _ore("rouen"),
    },
}

# Grandes villes françaises : consommation énergétique annuelle (ORE)
for _cid, _name, _lat, _lon in [
    ("paris", "Paris", 48.8566, 2.3522),
    ("marseille", "Marseille", 43.2965, 5.3698),
    ("lyon", "Lyon", 45.7640, 4.8357),
    ("toulouse", "Toulouse", 43.6047, 1.4442),
    ("nice", "Nice", 43.7102, 7.2620),
    ("nantes", "Nantes", 47.2184, -1.5536),
    ("montpellier", "Montpellier", 43.6108, 3.8767),
    ("strasbourg", "Strasbourg", 48.5734, 7.7521),
    ("bordeaux", "Bordeaux", 44.8378, -0.5792),
    ("lille", "Lille", 50.6292, 3.0573),
]:
    CITIES[_cid] = {"name": _name, "country": "France", "lat": _lat, "lon": _lon,
                    "holidays": "FR", "services": _ore(_cid)}


def get_city(city_id: str) -> dict:
    if city_id not in CITIES:
        raise KeyError(city_id)
    return CITIES[city_id]


def get_service(city_id: str, service_id: str) -> dict:
    for s in get_city(city_id)["services"]:
        if s["id"] == service_id:
            return s
    raise KeyError(f"{city_id}/{service_id}")


def all_services(freq: str | None = None):
    for cid, c in CITIES.items():
        for s in c["services"]:
            if freq is None or s["freq"] == freq:
                yield cid, s
