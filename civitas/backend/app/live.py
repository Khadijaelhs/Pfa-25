"""Rafraîchissement en direct depuis les portails open data (API Socrata).

Exécuté depuis la machine qui héberge Civitas : récupère les comptages
QUOTIDIENS exacts depuis 2023 (date_trunc_ymd), les enregistre dans
data/live/, puis les séries hebdomadaires sont recalculées.
"""
from __future__ import annotations

import json
import urllib.parse
import urllib.request

import pandas as pd

from .cities import CITIES, SOCRATA
from .data import LIVE, clear_cache

USER_AGENT = "Civitas/1.0 (projet PFA - tableau de bord services publics)"


def socrata_url(city: str, where_extra: str | None, since: str = "2023-01-01", limit: int = 50000) -> str:
    cfg = SOCRATA[city]
    f = cfg["date_field"]
    where = f"{f} >= '{since}T00:00:00'"
    if where_extra:
        where += f" AND {where_extra}"
    params = {"$select": f"date_trunc_ymd({f}) AS d, count(*) AS n", "$where": where,
              "$group": "d", "$order": "d", "$limit": str(limit)}
    return f"https://{cfg['domain']}/resource/{cfg['dataset']}.json?" + urllib.parse.urlencode(params)


def fetch_json(url: str, timeout: int = 120) -> list[dict]:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:  # noqa: S310 (URL construite en interne)
        return json.loads(r.read().decode("utf-8"))


def refresh_city(city: str, since: str = "2023-01-01") -> dict:
    if city not in SOCRATA:
        raise ValueError(f"Pas de source en direct pour {city}")
    LIVE.mkdir(parents=True, exist_ok=True)
    report = {}
    for svc in CITIES[city]["services"]:
        if svc["loader"] != "socrata_weekly":
            continue
        rows = fetch_json(socrata_url(city, svc.get("where"), since))
        if not rows:
            report[svc["id"]] = "aucune donnée"
            continue
        df = pd.DataFrame(rows)
        df["date"] = pd.to_datetime(df["d"]).dt.date
        df["n"] = df["n"].astype(int)
        # on exclut le jour en cours (incomplet)
        df = df[df["date"] < pd.Timestamp.today().date()]
        df[["date", "n"]].to_csv(LIVE / f"{city}__{svc['id']}.csv", index=False)
        report[svc["id"]] = {"jours": int(len(df)), "du": str(df["date"].min()), "au": str(df["date"].max())}
    clear_cache()
    return report
